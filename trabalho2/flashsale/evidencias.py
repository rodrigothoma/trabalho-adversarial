"""Registro de evidências: um JSONL com cada etapa do ciclo e saída no console.

Cada linha de ``eventos.jsonl`` tem o formato::

    {"rodada": 2, "etapa": "acao|resposta|observacao|adaptacao|...",
     "agente": "scalper|plataforma|ambiente", "dados": {...}}

As etapas seguem o ciclo do enunciado: ação -> resposta -> observação -> adaptação.
"""

from __future__ import annotations

import dataclasses
import json
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any

from pydantic import BaseModel
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from .contratos import DecisaoAtaque, DecisaoDefesa, ResultadoRodada


def serializar(obj: Any) -> Any:
    """Converte dataclasses, pydantic, enums e propriedades úteis em JSON puro."""
    if isinstance(obj, Enum):
        return obj.value
    if isinstance(obj, BaseModel):
        return serializar(obj.model_dump())
    if dataclasses.is_dataclass(obj) and not isinstance(obj, type):
        dados = {f.name: serializar(getattr(obj, f.name)) for f in dataclasses.fields(obj)}
        # inclui propriedades calculadas (lucro, indice_justica, atrito...)
        for nome in dir(type(obj)):
            if isinstance(getattr(type(obj), nome, None), property):
                dados[nome] = serializar(getattr(obj, nome))
        return dados
    if isinstance(obj, dict):
        return {str(serializar(k)): serializar(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple, set)):
        return [serializar(v) for v in obj]
    if isinstance(obj, float):
        return round(obj, 4)
    return obj


class RegistroEvidencias:
    """Grava eventos em ``<pasta>/eventos.jsonl`` e mostra um resumo no console."""

    def __init__(self, pasta_base: Path, rotulo: str, console: Console | None = None, silencioso: bool = False):
        carimbo = datetime.now().strftime("%Y%m%d-%H%M%S")
        self.pasta = Path(pasta_base) / f"{carimbo}_{rotulo}"
        self.pasta.mkdir(parents=True, exist_ok=True)
        self.arquivo = self.pasta / "eventos.jsonl"
        self.arquivo.write_text("", encoding="utf-8")
        self.console = console or Console()
        self.silencioso = silencioso
        self.eventos: list[dict[str, Any]] = []

    # -- gravação -----------------------------------------------------------

    def registrar(self, rodada: int, etapa: str, agente: str, dados: Any) -> None:
        evento = {"rodada": rodada, "etapa": etapa, "agente": agente, "dados": serializar(dados)}
        self.eventos.append(evento)
        with self.arquivo.open("a", encoding="utf-8") as f:
            f.write(json.dumps(evento, ensure_ascii=False) + "\n")

    def salvar_json(self, nome: str, dados: Any) -> Path:
        caminho = self.pasta / nome
        caminho.write_text(json.dumps(serializar(dados), ensure_ascii=False, indent=2), encoding="utf-8")
        return caminho

    # -- console ------------------------------------------------------------

    def cabecalho(self, titulo: str, subtitulo: str) -> None:
        if not self.silencioso:
            self.console.print(Panel(subtitulo, title=titulo, border_style="cyan"))

    def mostrar_decisoes(self, rodada: int, ataque: DecisaoAtaque, defesa: DecisaoDefesa) -> None:
        if self.silencioso:
            return
        tabela = Table(title=f"Rodada {rodada} — decisões (ação)", show_lines=True, expand=True)
        tabela.add_column("Agente", style="bold")
        tabela.add_column("Escolha")
        tabela.add_column("Fonte", justify="center")
        tabela.add_column("Justificativa")
        def texto(d) -> str:
            if d.observacao_validacao:
                return f"{d.justificativa}\n[magenta]⛔ controle: {d.observacao_validacao}[/magenta]"
            return d.justificativa

        tabela.add_row(
            "[red]Scalper[/red]",
            f"{ataque.acao.value}\n(intensidade {ataque.intensidade})",
            ataque.fonte,
            texto(ataque),
        )
        tabela.add_row(
            "[green]Plataforma[/green]",
            f"{defesa.acao.value}" + (f"\n(parâmetro {defesa.parametro})" if defesa.parametro else ""),
            defesa.fonte,
            texto(defesa),
        )
        self.console.print(tabela)

    def mostrar_resultado(self, r: ResultadoRodada) -> None:
        if self.silencioso:
            return
        oa, od = r.obs_atacante, r.obs_defensor
        tabela = Table(title=f"Rodada {r.rodada} — resposta e observações", show_lines=True, expand=True)
        tabela.add_column("Visão", style="bold")
        tabela.add_column("Conteúdo")
        tabela.add_row(
            "Verdade (só métricas)",
            f"humanos {r.unidades_humanos} un. | bots {r.unidades_bots} un. | "
            f"justiça {r.indice_justica:.0%} | atrito {r.atrito:.0%}",
        )
        tabela.add_row(
            "[red]Scalper observa[/red]",
            f"status {oa.respostas_por_status} | obteve {oa.unidades_obtidas} un. | "
            f"custo R$ {oa.custo:,.0f} | lucro R$ {oa.lucro:,.0f}"
            + (" | Retry-After" if oa.retry_after_visto else "")
            + (" | redirecionado p/ fila" if oa.redirecionado_para_fila else "")
            + (f" | avisos: {'; '.join(oa.avisos_publicos)}" if oa.avisos_publicos else ""),
        )
        tabela.add_row(
            "[green]Plataforma observa[/green]",
            f"{od.total_requisicoes} req de {od.ips_distintos} IPs | top IP {od.concentracao_top_ip:.0%} | "
            f"datacenter {od.fracao_datacenter:.0%} | contas novas {od.fracao_contas_novas:.0%} | "
            f"vendas suspeitas {od.fracao_vendas_suspeitas:.0%} | reclamações {od.reclamacoes}",
        )
        self.console.print(tabela)

    def mostrar_texto(self, texto: str, estilo: str = "dim") -> None:
        if not self.silencioso:
            self.console.print(texto, style=estilo)
