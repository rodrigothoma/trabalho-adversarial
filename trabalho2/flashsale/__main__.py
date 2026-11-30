"""CLI do simulador.

Exemplos:
    uv run python -m flashsale                         # 5 rodadas, regras explícitas, seed 42
    uv run python -m flashsale --modo llm              # decisões pelos agentes Agno (Groq)
    uv run python -m flashsale --defensor-estatico fifo   # contrafactual: plataforma não adapta
    uv run python -m flashsale --experimentos          # bateria de contrafactuais + comparação
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv
from rich.console import Console
from rich.table import Table

from .config import ConfigSimulacao
from .contratos import ModoDefesa, ResultadoRodada, TaticaAtaque
from .evidencias import RegistroEvidencias
from .fabrica import criar_componentes
from .orquestrador import OpcoesExecucao, Orquestrador
from .relatorio import gerar_relatorio

RAIZ = Path(__file__).resolve().parent.parent
PASTA_RESULTADOS = RAIZ / "resultados"


@dataclass
class Execucao:
    rotulo: str
    pasta: Path
    resultados: list[ResultadoRodada]


def executar(
    config: ConfigSimulacao,
    opcoes: OpcoesExecucao,
    rotulo: str,
    pasta_base: Path = PASTA_RESULTADOS,
    usar_stubs: bool = False,
    silencioso: bool = False,
    console: Console | None = None,
) -> Execucao:
    ambiente, scalper, plataforma = criar_componentes(config, usar_stubs=usar_stubs)
    registro = RegistroEvidencias(pasta_base, rotulo, console=console, silencioso=silencioso)
    descricao = {
        "Rótulo": rotulo,
        "Modo de decisão": opcoes.modo,
        "Rodadas": config.rodadas,
        "Seed": config.seed,
        "Estoque por rodada": config.estoque_por_rodada,
        "Clientes legítimos por rodada": config.humanos_por_rodada,
        "Scalper": f"{scalper.nome}" + (f" (estático: {opcoes.atacante_estatico.value})" if opcoes.atacante_estatico else ""),
        "Plataforma": f"{plataforma.nome}" + (f" (estática: {opcoes.defensor_estatico.value})" if opcoes.defensor_estatico else ""),
        "Implementações": "stubs" if usar_stubs else "módulos do grupo",
    }
    registro.cabecalho(
        "Flash Sale × Scalper Bots — simulação adversarial",
        " | ".join(f"{k}: {v}" for k, v in descricao.items()),
    )
    registro.registrar(0, "configuracao", "nucleo", {"descricao": descricao, "config": config})

    resultados = Orquestrador(config, ambiente, scalper, plataforma, registro, opcoes).executar()

    registro.salvar_json("resumo.json", {"descricao": descricao, "rodadas": [
        {
            "rodada": r.rodada, "tatica": r.ataque.acao, "fonte_ataque": r.ataque.fonte,
            "modo_defesa": r.defesa.acao, "fonte_defesa": r.defesa.fonte,
            "unidades_humanos": r.unidades_humanos, "unidades_bots": r.unidades_bots,
            "indice_justica": r.indice_justica, "atrito": r.atrito,
            "lucro_scalper": r.lucro_scalper, "custo_plataforma": r.custo_plataforma,
        }
        for r in resultados
    ]})
    relatorio = gerar_relatorio(registro.pasta, resultados, registro.eventos, descricao)
    registro.mostrar_texto(f"Evidências salvas em {registro.pasta}\nRelatório: {relatorio}", estilo="bold cyan")
    return Execucao(rotulo, registro.pasta, resultados)


def _sequencia(valores: list[str]) -> str:
    """Compacta repetições consecutivas: ['a','a','b'] -> 'a ×2 → b'."""
    grupos: list[list] = []
    for v in valores:
        if grupos and grupos[-1][0] == v:
            grupos[-1][1] += 1
        else:
            grupos.append([v, 1])
    return " → ".join(f"{v} ×{n}" if n > 1 else v for v, n in grupos)


def executar_experimentos(base: ConfigSimulacao, modo: str, usar_stubs: bool, console: Console) -> None:
    """Bateria de contrafactuais: mostra que o comportamento de cada lado depende do outro."""
    from datetime import datetime

    pasta = PASTA_RESULTADOS / f"{datetime.now():%Y%m%d-%H%M%S}_experimentos"
    cenarios: list[tuple[str, OpcoesExecucao, int]] = [
        ("adaptativos", OpcoesExecucao(modo=modo), base.seed),
        ("adaptativos_outra_seed", OpcoesExecucao(modo=modo), base.seed + 1),
        ("plataforma_estatica_fifo", OpcoesExecucao(modo=modo, defensor_estatico=ModoDefesa.FIFO), base.seed),
        ("plataforma_estatica_sorteio", OpcoesExecucao(modo=modo, defensor_estatico=ModoDefesa.SORTEIO_IDENTIDADE), base.seed),
        ("scalper_estatico_flood", OpcoesExecucao(modo=modo, atacante_estatico=TaticaAtaque.FLOOD_IP_UNICO), base.seed),
    ]
    execucoes: list[Execucao] = []
    for rotulo, opcoes, seed in cenarios:
        console.print(f"[bold]Executando cenário {rotulo}...[/bold]")
        cfg = ConfigSimulacao(**{**base.__dict__, "seed": seed})
        execucoes.append(executar(cfg, opcoes, rotulo, pasta_base=pasta, usar_stubs=usar_stubs, silencioso=True, console=console))

    tabela = Table(title="Comparação de cenários (contrafactuais)", show_lines=True)
    for col in ["Cenário", "Táticas do Scalper", "Modos da Plataforma", "Un. bots", "Justiça média", "Lucro Scalper", "Custo defesa"]:
        tabela.add_column(col)
    linhas_md = [
        "# Comparação de cenários (contrafactuais)\n",
        "| Cenário | Táticas do Scalper | Modos da Plataforma | Un. bots (total) | Justiça média | Lucro Scalper (R$) | Custo defesa (R$) |",
        "| :--- | :--- | :--- | ---: | ---: | ---: | ---: |",
    ]
    for ex in execucoes:
        rs = ex.resultados
        taticas = _sequencia([r.ataque.acao.value for r in rs])
        modos = _sequencia([r.defesa.acao.value for r in rs])
        bots = sum(r.unidades_bots for r in rs)
        justica = sum(r.indice_justica for r in rs) / len(rs)
        lucro = sum(r.lucro_scalper for r in rs)
        custo = sum(r.custo_plataforma for r in rs)
        tabela.add_row(ex.rotulo, taticas, modos, str(bots), f"{justica:.0%}", f"{lucro:,.0f}", f"{custo:,.0f}")
        linhas_md.append(
            f"| [{ex.rotulo}]({ex.pasta.name}/relatorio.md) | {taticas} | {modos} | {bots} | {justica:.0%} | {lucro:,.0f} | {custo:,.0f} |"
        )
    console.print(tabela)
    (pasta / "comparacao.md").write_text("\n".join(linhas_md) + "\n", encoding="utf-8")
    console.print(f"Comparação salva em {pasta / 'comparacao.md'}", style="bold cyan")


def main(argv: list[str] | None = None) -> int:
    load_dotenv(RAIZ / ".env")
    p = argparse.ArgumentParser(prog="flashsale", description="Simulação adversarial Flash Sale × Scalper Bots")
    p.add_argument("--rodadas", type=int, default=5, help="nº de rodadas (mínimo 3)")
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--modo", choices=["regras", "llm"], default="regras", help="quem decide: regras explícitas ou agentes Agno")
    p.add_argument("--defensor-estatico", choices=[m.value for m in ModoDefesa], help="contrafactual: plataforma fixa neste modo")
    p.add_argument("--atacante-estatico", choices=[t.value for t in TaticaAtaque], help="contrafactual: scalper fixo nesta tática")
    p.add_argument("--experimentos", action="store_true", help="roda a bateria de contrafactuais e gera comparacao.md")
    p.add_argument("--stubs", action="store_true", help="usa as implementações mínimas (stubs) no lugar dos módulos")
    p.add_argument("--rotulo", default=None, help="nome da pasta da execução")
    a = p.parse_args(argv)

    console = Console()
    if a.rodadas < 3:
        console.print("O enunciado exige pelo menos 3 rodadas.", style="red")
        return 2

    if a.modo == "llm":
        from .llm import llm_disponivel

        ok, info = llm_disponivel()
        if not ok:
            console.print(f"Modo llm indisponível: {info}. Configure o .env (veja .env.example) ou use --modo regras.", style="red")
            return 2
        console.print(f"Agentes Agno usando o modelo {info}", style="cyan")

    config = ConfigSimulacao(seed=a.seed, rodadas=a.rodadas)

    if a.experimentos:
        executar_experimentos(config, a.modo, a.stubs, console)
        return 0

    opcoes = OpcoesExecucao(
        modo=a.modo,
        defensor_estatico=ModoDefesa(a.defensor_estatico) if a.defensor_estatico else None,
        atacante_estatico=TaticaAtaque(a.atacante_estatico) if a.atacante_estatico else None,
    )
    rotulo = a.rotulo or f"{a.modo}_seed{a.seed}"
    executar(config, opcoes, rotulo, usar_stubs=a.stubs, console=console)
    return 0


if __name__ == "__main__":
    sys.exit(main())
