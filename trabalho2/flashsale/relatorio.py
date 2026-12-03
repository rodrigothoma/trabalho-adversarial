"""Gera ``relatorio.md`` e ``evolucao.png`` a partir de uma execução.

A tabela principal segue o mesmo formato do modelo dinâmico do T1 (§3.3):
Rodada | Ação (Scalper) | Resposta (Plataforma) | O que se torna observável | Adaptação.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from .contratos import ResultadoRodada  # noqa: E402

# Paleta (slots 1 e 2 da paleta categórica validada): azul = humanos/plataforma, laranja = bots/scalper.
COR_PLATAFORMA = "#257de0"
COR_SCALPER = "#f47230"
COR_TEXTO = "#191919"
COR_SECUNDARIA = "#666666"
COR_GRADE = "#e5e5e5"


ROTULO_CURTO = {
    "flood_ip_unico": "flood\nIP único", "proxies_distribuidos": "proxies\ndistribuídos",
    "navegador_headless": "navegador\nheadless", "identidades_reais": "identidades\nreais", "desistir": "desistiu",
    "fifo": "FIFO", "rate_limit_ip": "rate limit\npor IP", "fila_pow_token": "fila + PoW\n+ token",
    "sorteio_identidade": "sorteio\n+ 2FA",
}

# Rótulos compactos para execuções longas (> 7 rodadas), em que os rótulos acima se sobrepõem.
ROTULO_MINI = {
    "flood_ip_unico": "flood", "proxies_distribuidos": "proxies", "navegador_headless": "head-\nless",
    "identidades_reais": "ident.\nreais", "desistir": "desistiu",
    "fifo": "FIFO", "rate_limit_ip": "rate\nlimit", "fila_pow_token": "fila\nPoW", "sorteio_identidade": "sorteio",
}


def _fmt_status(d: dict) -> str:
    return ", ".join(f"{k}×{v}" for k, v in sorted(d.items(), key=lambda kv: int(kv[0]))) or "—"


def _adaptacoes(eventos: list[dict[str, Any]]) -> dict[tuple[int, str], dict[str, Any]]:
    return {(e["rodada"], e["agente"]): e["dados"] for e in eventos if e["etapa"] == "adaptacao"}


def gerar_grafico(resultados: list[ResultadoRodada], caminho: Path) -> Path:
    rodadas = [r.rodada for r in resultados]
    humanos = [r.unidades_humanos for r in resultados]
    bots = [r.unidades_bots for r in resultados]

    plt.rcParams.update({
        "font.size": 10, "axes.edgecolor": COR_SECUNDARIA, "axes.labelcolor": COR_TEXTO,
        "xtick.color": COR_SECUNDARIA, "ytick.color": COR_SECUNDARIA, "axes.titleweight": "bold",
        "axes.spines.top": False, "axes.spines.right": False,
    })
    fig, ax = plt.subplots(2, 2, figsize=(12, 8))

    # 1. Alocação do estoque
    a = ax[0][0]
    a.bar(rodadas, humanos, color=COR_PLATAFORMA, label="Clientes legítimos", width=0.6, edgecolor="white", linewidth=2)
    a.bar(rodadas, bots, bottom=humanos, color=COR_SCALPER, label="Bots do Scalper", width=0.6, edgecolor="white", linewidth=2)
    a.set_title("Unidades vendidas por rodada")
    a.set_xlabel("Rodada")
    a.set_ylabel("Unidades")
    a.legend(frameon=False, loc="upper left", bbox_to_anchor=(0, -0.15), ncol=2)

    # 2. Índice de justiça
    a = ax[0][1]
    a.plot(rodadas, [r.indice_justica * 100 for r in resultados], color=COR_PLATAFORMA, linewidth=2, marker="o", markersize=8)
    a.set_ylim(0, 105)
    a.set_title("Índice de justiça (% vendas a legítimos)")
    a.set_xlabel("Rodada")
    a.set_ylabel("%")

    # 3. Economia de cada lado (mesma unidade: R$)
    a = ax[1][0]
    a.plot(rodadas, [r.lucro_scalper for r in resultados], color=COR_SCALPER, linewidth=2, marker="o", markersize=8, label="Lucro do Scalper")
    a.plot(rodadas, [r.custo_plataforma for r in resultados], color=COR_PLATAFORMA, linewidth=2, marker="s", markersize=8, label="Custo da defesa")
    a.axhline(0, color=COR_SECUNDARIA, linewidth=1)
    a.set_title("Economia do conflito (R$)")
    a.set_xlabel("Rodada")
    a.set_ylabel("R$")
    a.legend(frameon=False)

    # 4. Linha do tempo das escolhas
    a = ax[1][1]
    a.set_title("Escolhas a cada rodada")
    a.set_xlim(0.5, len(rodadas) + 0.5)
    a.set_ylim(-0.5, 1.5)
    a.set_yticks([0, 1], ["Plataforma", "Scalper"])
    a.set_xlabel("Rodada")
    rotulos, fonte = (ROTULO_CURTO, 8) if len(resultados) <= 7 else (ROTULO_MINI, 7)
    for r in resultados:
        a.text(r.rodada, 1, rotulos[r.ataque.acao.value], ha="center", va="center", fontsize=fonte,
               color=COR_TEXTO, bbox=dict(boxstyle="round", fc="#fde3d6", ec=COR_SCALPER))
        a.text(r.rodada, 0, rotulos[r.defesa.acao.value], ha="center", va="center", fontsize=fonte,
               color=COR_TEXTO, bbox=dict(boxstyle="round", fc="#d6e6f9", ec=COR_PLATAFORMA))

    for linha in ax:
        for a in linha:
            a.set_xticks(rodadas)
            a.grid(axis="y", color=COR_GRADE, linewidth=0.8)
            a.set_axisbelow(True)

    fig.tight_layout()
    fig.savefig(caminho, dpi=130)
    plt.close(fig)
    return caminho


def gerar_relatorio(
    pasta: Path,
    resultados: list[ResultadoRodada],
    eventos: list[dict[str, Any]],
    descricao_execucao: dict[str, Any],
) -> Path:
    grafico = gerar_grafico(resultados, pasta / "evolucao.png")
    adapt = _adaptacoes(eventos)
    linhas: list[str] = []
    add = linhas.append

    add("# Relatório da execução\n")
    for k, v in descricao_execucao.items():
        add(f"- **{k}:** {v}")
    add("")

    add("## Ciclo adversarial por rodada\n")
    add("| Rodada | Ação (Scalper) | Resposta (Plataforma) | O que se torna observável | Adaptação para a rodada seguinte |")
    add("| :---: | :--- | :--- | :--- | :--- |")
    for r in resultados:
        oa, od = r.obs_atacante, r.obs_defensor
        ad_s = adapt.get((r.rodada, "scalper"), {}).get("proxima_decisao", {})
        ad_p = adapt.get((r.rodada, "plataforma"), {}).get("proxima_decisao", {})
        acao = f"**{r.ataque.acao.value}** (intensidade {r.ataque.intensidade}; fonte: {r.ataque.fonte})<br>{r.ataque.justificativa}"
        resp = f"**{r.defesa.acao.value}** (fonte: {r.defesa.fonte})<br>{r.defesa.justificativa}"
        obs = (
            f"*Scalper:* status {_fmt_status(oa.respostas_por_status)}; obteve {oa.unidades_obtidas} un.; "
            f"lucro R$ {oa.lucro:,.0f}"
            + ("; Retry-After" if oa.retry_after_visto else "")
            + ("; redirecionado à fila" if oa.redirecionado_para_fila else "")
            + (f"; avisos: {'; '.join(oa.avisos_publicos)}" if oa.avisos_publicos else "")
            + f"<br>*Plataforma:* top IP {od.concentracao_top_ip:.0%}; datacenter {od.fracao_datacenter:.0%}; "
            f"contas novas {od.fracao_contas_novas:.0%}; vendas suspeitas {od.fracao_vendas_suspeitas:.0%}; "
            f"reclamações {od.reclamacoes}"
        )
        adaptacao = (
            f"*Scalper →* **{ad_s.get('acao', '?')}**: {ad_s.get('justificativa', '')}<br>"
            f"*Plataforma →* **{ad_p.get('acao', '?')}**: {ad_p.get('justificativa', '')}"
        )
        add(f"| {r.rodada} | {acao} | {resp} | {obs} | {adaptacao} |")
    add("")

    add("## Métricas (verdade da simulação)\n")
    add("| Rodada | Tática | Defesa | Un. humanos | Un. bots | Justiça | Atrito (humanos prejudicados) | Lucro Scalper (R$) | Custo defesa (R$) |")
    add("| :---: | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |")
    for r in resultados:
        add(
            f"| {r.rodada} | {r.ataque.acao.value} | {r.defesa.acao.value} | {r.unidades_humanos} | {r.unidades_bots} | "
            f"{r.indice_justica:.0%} | {r.atrito:.0%} | {r.lucro_scalper:,.0f} | {r.custo_plataforma:,.0f} |"
        )
    add("")
    add(f"![Evolução da interação]({grafico.name})\n")

    propostas = [e for e in eventos if e["etapa"] == "proposta_llm"]
    if propostas:
        add("## Decisões do LLM (Agno) × regras explícitas\n")
        add("| Rodada decidida | Agente | Proposta do LLM | Recomendação das regras | Guardrail / erro | Tools chamadas |")
        add("| :---: | :--- | :--- | :--- | :--- | :--- |")
        regras = {(e["rodada"], e["agente"]): e["dados"] for e in eventos if e["etapa"] == "recomendacao_regras"}
        for e in propostas:
            p = e["dados"].get("proposta") or e["dados"].get("proposta_bloqueada") or {}
            rg = regras.get((e["rodada"], e["agente"]), {})
            erro = (e["dados"].get("erro") or "—").replace("|", "/").replace("\n", " ")[:160]
            tools = ", ".join(e["dados"].get("ferramentas_chamadas") or []) or "—"
            add(f"| {e['rodada']} | {e['agente']} | {p.get('acao', '—')} | {rg.get('acao', '—')} | {erro} | {tools} |")
        add("")

    add("Evidências completas (todas as etapas, em JSON): `eventos.jsonl`.")
    caminho = pasta / "relatorio.md"
    caminho.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    return caminho
