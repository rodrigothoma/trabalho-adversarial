"""Testes do núcleo: loop de rodadas, evidências, relatório e fallback do LLM."""

from __future__ import annotations

import json

import pytest

from flashsale.__main__ import executar
from flashsale.config import ConfigSimulacao
from flashsale.contratos import ModoDefesa, PropostaAtaque, TaticaAtaque
from flashsale.evidencias import RegistroEvidencias
from flashsale.fabrica import criar_componentes
from flashsale.llm import RespostaLLM
from flashsale.orquestrador import OpcoesExecucao, Orquestrador


@pytest.mark.parametrize("usar_stubs", [True, False])
def test_execucao_de_3_rodadas_gera_todas_as_evidencias(tmp_path, usar_stubs):
    ex = executar(ConfigSimulacao(rodadas=3), OpcoesExecucao(), "teste", pasta_base=tmp_path,
                  usar_stubs=usar_stubs, silencioso=True)
    assert len(ex.resultados) == 3
    eventos = [json.loads(l) for l in (ex.pasta / "eventos.jsonl").read_text().splitlines()]
    for r in (1, 2, 3):
        etapas = {(e["etapa"], e["agente"]) for e in eventos if e["rodada"] == r}
        for esperado in [("acao", "scalper"), ("acao", "plataforma"), ("resposta", "ambiente"),
                         ("observacao", "scalper"), ("observacao", "plataforma"),
                         ("adaptacao", "scalper"), ("adaptacao", "plataforma")]:
            assert esperado in etapas, f"rodada {r} sem a etapa {esperado}"
    for arquivo in ("relatorio.md", "evolucao.png", "resumo.json"):
        assert (ex.pasta / arquivo).exists()


def test_exige_pelo_menos_3_rodadas(tmp_path):
    cfg = ConfigSimulacao(rodadas=2)
    amb, sc, pl = criar_componentes(cfg, usar_stubs=True)
    orq = Orquestrador(cfg, amb, sc, pl, RegistroEvidencias(tmp_path, "x", silencioso=True))
    with pytest.raises(ValueError):
        orq.executar()


def test_contrafactual_estatico_nao_muda(tmp_path):
    ex = executar(ConfigSimulacao(rodadas=3), OpcoesExecucao(defensor_estatico=ModoDefesa.SORTEIO_IDENTIDADE),
                  "estatico", pasta_base=tmp_path, silencioso=True)
    assert {r.defesa.acao for r in ex.resultados} == {ModoDefesa.SORTEIO_IDENTIDADE}
    assert all(r.defesa.fonte == "estatica" for r in ex.resultados)


class _DecisorFalso:
    def __init__(self, proposta=None, erro=None):
        self.proposta, self.erro = proposta, erro

    def propor(self, rodada, historico):
        return RespostaLLM(self.proposta, self.erro, None, [])


def _orquestrador_com_llm_falso(tmp_path, decisor):
    cfg = ConfigSimulacao(rodadas=3)
    amb, sc, pl = criar_componentes(cfg, usar_stubs=True)
    orq = Orquestrador(cfg, amb, sc, pl, RegistroEvidencias(tmp_path, "llm", silencioso=True))
    orq._llm_scalper = decisor
    return orq


def test_llm_valido_e_usado(tmp_path):
    prop = PropostaAtaque(acao=TaticaAtaque.PROXIES_DISTRIBUIDOS, intensidade=100,
                          justificativa="vi 429", hipotese_sobre_adversario="rate limit")
    orq = _orquestrador_com_llm_falso(tmp_path, _DecisorFalso(prop))
    d = orq._decidir_ataque(2)
    assert d.fonte == "llm" and d.acao == TaticaAtaque.PROXIES_DISTRIBUIDOS


def test_llm_invalido_cai_nas_regras(tmp_path):
    prop = PropostaAtaque(acao=TaticaAtaque.IDENTIDADES_REAIS, intensidade=10_000,
                          justificativa="tudo", hipotese_sobre_adversario="?")
    orq = _orquestrador_com_llm_falso(tmp_path, _DecisorFalso(prop))
    d = orq._decidir_ataque(2)
    assert d.fonte == "llm->fallback" and "rejeitada" in d.observacao_validacao


def test_erro_do_llm_cai_nas_regras(tmp_path):
    orq = _orquestrador_com_llm_falso(tmp_path, _DecisorFalso(erro="RateLimitError"))
    d = orq._decidir_ataque(2)
    assert d.fonte == "llm->fallback" and d.observacao_validacao == "RateLimitError"
