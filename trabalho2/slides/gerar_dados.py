"""Gera ``slides/dados.js`` a partir das execuções commitadas em ``resultados/exemplo/``.

Os slides não têm números digitados à mão: o replay, a matriz tática × defesa e a
tabela de contrafactuais vêm daqui. Para atualizar depois de uma nova execução:

    cd trabalho2
    uv run python -m flashsale --rodadas 12 --seed 42 --rotulo canonica   # copiar para resultados/exemplo/canonica
    uv run python slides/gerar_dados.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from statistics import mean

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from flashsale.ambiente.checkout import AmbienteFlashSale  # noqa: E402
from flashsale.config import ConfigSimulacao  # noqa: E402
from flashsale.contratos import DecisaoAtaque, DecisaoDefesa, ModoDefesa, TaticaAtaque  # noqa: E402

EXEMPLO = RAIZ / "resultados" / "exemplo"
SAIDA = Path(__file__).with_name("dados.js")
SEEDS_MATRIZ = range(30)


def _eventos(pasta: Path) -> list[dict]:
    with (pasta / "eventos.jsonl").open(encoding="utf-8") as f:
        return [json.loads(linha) for linha in f]


def _primeira_frase(texto: str) -> str:
    return texto.split(". ")[0].rstrip(".") + "."


def rodadas_da_execucao(pasta: Path) -> list[dict]:
    eventos = _eventos(pasta)
    por = {(e["rodada"], e["etapa"], e["agente"]): e["dados"] for e in eventos}
    resumo = json.loads((pasta / "resumo.json").read_text(encoding="utf-8"))["rodadas"]
    saida = []
    for r in resumo:
        n = r["rodada"]
        oa = por[(n, "observacao", "scalper")]
        od = por[(n, "observacao", "plataforma")]
        ad_s = por[(n, "adaptacao", "scalper")]["proxima_decisao"]
        ad_p = por[(n, "adaptacao", "plataforma")]["proxima_decisao"]
        saida.append({
            "rodada": n,
            "tatica": r["tatica"],
            "intensidade": por[(n, "acao", "scalper")]["intensidade"],
            "modo": r["modo_defesa"],
            "bots": r["unidades_bots"],
            "humanos": r["unidades_humanos"],
            "justica": r["indice_justica"],
            "atrito": r["atrito"],
            "lucro": r["lucro_scalper"],
            "custo": r["custo_plataforma"],
            "obsScalper": {
                "status": oa["respostas_por_status"],
                "avisos": oa["avisos_publicos"],
                "retryAfter": oa["retry_after_visto"],
                "fila": oa["redirecionado_para_fila"],
                "unidades": oa["unidades_obtidas"],
            },
            "obsPlataforma": {
                "topIp": od["concentracao_top_ip"],
                "datacenter": od["fracao_datacenter"],
                "contasNovas": od["fracao_contas_novas"],
                "suspeitas": od["fracao_vendas_suspeitas"],
                "reclamacoes": od["reclamacoes"],
                "requisicoes": od["total_requisicoes"],
            },
            "proxScalper": {"acao": ad_s["acao"], "hipotese": ad_s["hipotese_sobre_adversario"],
                            "justificativa": ad_s["justificativa"]},
            "proxPlataforma": {"acao": ad_p["acao"], "resumo": _primeira_frase(ad_p["justificativa"]),
                               "justificativa": ad_p["justificativa"]},
        })
    return saida


def matriz_tatica_defesa() -> dict:
    taticas = [t for t in TaticaAtaque if t != TaticaAtaque.DESISTIR]
    linhas, atrito = [], {}
    for t in taticas:
        linha = []
        for m in ModoDefesa:
            bots, lucro, at = [], [], []
            for s in SEEDS_MATRIZ:
                cfg = ConfigSimulacao(seed=s)
                ataque = DecisaoAtaque(acao=t, intensidade=cfg.custos_tatica[t].intensidade_padrao,
                                       justificativa="matriz", hipotese_sobre_adversario="-")
                defesa = DecisaoDefesa(acao=m, parametro=cfg.perfis_defesa[m].parametro_padrao,
                                       justificativa="matriz", hipotese_sobre_adversario="-")
                r = AmbienteFlashSale(cfg).executar_rodada(1, ataque, defesa)
                bots.append(r.unidades_bots)
                lucro.append(r.lucro_scalper)
                at.append(r.atrito)
            linha.append({"bots": round(mean(bots), 1), "lucro": round(mean(lucro))})
            atrito[m.value] = round(mean(at), 3)
        linhas.append({"tatica": t.value, "celulas": linha})
    return {"defesas": [m.value for m in ModoDefesa], "linhas": linhas, "atrito": atrito, "seeds": len(SEEDS_MATRIZ)}


def experimentos() -> list[dict]:
    pasta = EXEMPLO / "experimentos"
    saida = []
    for sub in ["adaptativos", "plataforma_estatica_fifo", "plataforma_estatica_sorteio",
                "scalper_estatico_flood", "adaptativos_outra_seed"]:
        rs = json.loads((pasta / sub / "resumo.json").read_text(encoding="utf-8"))["rodadas"]
        saida.append({
            "cenario": sub,
            "taticas": [r["tatica"] for r in rs],
            "modos": [r["modo_defesa"] for r in rs],
            "bots": sum(r["unidades_bots"] for r in rs),
            "justica": mean(r["indice_justica"] for r in rs),
            "lucro": sum(r["lucro_scalper"] for r in rs),
            "custo": sum(r["custo_plataforma"] for r in rs),
        })
    return saida


def execucao_llm() -> list[dict]:
    pasta = EXEMPLO / "llm"
    if not (pasta / "eventos.jsonl").exists():
        return []
    eventos = _eventos(pasta)
    regras = {(e["rodada"], e["agente"]): e["dados"] for e in eventos if e["etapa"] == "recomendacao_regras"}
    saida = []
    for e in eventos:
        if e["etapa"] != "proposta_llm":
            continue
        d = e["dados"]
        proposta = d.get("proposta") or d.get("proposta_bloqueada") or {}
        saida.append({
            "rodada": e["rodada"],
            "agente": e["agente"],
            "llm": proposta.get("acao"),
            "regras": regras.get((e["rodada"], e["agente"]), {}).get("acao"),
            "justificativa": proposta.get("justificativa", ""),
            "bloqueio": d.get("bloqueio_guardrail"),
            "erro": d.get("erro"),
            "tools": d.get("ferramentas_chamadas") or [],
        })
    return saida


def main() -> None:
    dados = {
        "canonica": rodadas_da_execucao(EXEMPLO / "canonica"),
        "matriz": matriz_tatica_defesa(),
        "experimentos": experimentos(),
        "llm": execucao_llm(),
    }
    SAIDA.write_text(
        "// Gerado por slides/gerar_dados.py a partir de resultados/exemplo/. Não edite à mão.\n"
        f"window.DADOS = {json.dumps(dados, ensure_ascii=False, indent=1)};\n",
        encoding="utf-8",
    )
    print(f"{SAIDA} ({len(dados['canonica'])} rodadas, {len(dados['llm'])} propostas LLM)")


if __name__ == "__main__":
    main()
