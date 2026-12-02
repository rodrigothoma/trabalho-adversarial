"""Testes complementares do Agente Scalper (além dos testes de aceite).

Cobrem a manutenção da hipótese quando a tática contorna a defesa, a sondagem
depois de desistir, o "N/A" do tempo de esgotamento no contexto do LLM e o
guardrail ``validar``.
"""

from __future__ import annotations

from flashsale.agentes.scalper import TEMPO_NA, AgenteScalperAdaptativo
from flashsale.config import ConfigSimulacao
from flashsale.contratos import ModoDefesa as M
from flashsale.contratos import PropostaAtaque
from flashsale.contratos import TaticaAtaque as T

from .conftest import obs_atacante


def _flood_barrado(config, rodada=1):
    return obs_atacante(rodada=rodada, respostas_por_status={429: 1995, 200: 5}, retry_after_visto=True,
                        unidades_obtidas=5, receita=5 * config.margem_por_unidade)


def test_justificativa_cita_sinal_e_numeros(config):
    s = AgenteScalperAdaptativo(config)
    s.observar(_flood_barrado(config))
    d = s.decidir_por_regras()
    assert "1995 de 2000 respostas 429" in d.justificativa
    assert "crença" in d.justificativa and "lucro esperado" in d.justificativa and "R$" in d.justificativa
    assert "rate_limit_ip" in d.hipotese_sobre_adversario


def test_proxies_sem_bloqueio_nao_derrubam_a_hipotese_de_rate_limit(config):
    s = AgenteScalperAdaptativo(config)
    s.observar(_flood_barrado(config))
    s.observar(obs_atacante(rodada=2, tatica_usada=T.PROXIES_DISTRIBUIDOS, intensidade=300, requisicoes_enviadas=300,
                            respostas_por_status={200: 100, 409: 200}, unidades_obtidas=100))
    assert s.hipotese.modo == M.RATE_LIMIT_IP
    assert s.decidir_por_regras().acao == T.PROXIES_DISTRIBUIDOS


def test_flood_sem_bloqueio_mostra_que_a_defesa_relaxou(config):
    s = AgenteScalperAdaptativo(config)
    s.observar(_flood_barrado(config))
    s.observar(obs_atacante(rodada=2))  # flood de novo, agora só 200/409
    assert s.hipotese.modo == M.FIFO


def test_sonda_com_a_tatica_mais_barata_depois_de_desistir(config):
    cfg = ConfigSimulacao(seed=config.seed, preco_promocional=500, preco_revenda=505)  # margem de R$ 5
    s = AgenteScalperAdaptativo(cfg)
    s.observar(_flood_barrado(cfg))
    assert s.decidir_por_regras().acao == T.DESISTIR
    vazia = dict(tatica_usada=T.DESISTIR, intensidade=0, requisicoes_enviadas=0, respostas_por_status={},
                 unidades_obtidas=0, custo=0.0, receita=0.0, tempo_esgotamento_ms=None)
    s.observar(obs_atacante(rodada=2, **vazia))
    assert s.decidir_por_regras().acao == T.DESISTIR
    s.observar(obs_atacante(rodada=3, **vazia))
    d = s.decidir_por_regras()  # 2 rodadas sem atacar: sonda para ver se a defesa relaxou
    assert d.acao == T.FLOOD_IP_UNICO and "Sondagem" in d.justificativa


def test_contexto_llm_mostra_na_quando_tempo_esgotamento_e_none(config):
    s = AgenteScalperAdaptativo(config)
    s.observar(obs_atacante(respostas_por_status={302: 2000}, redirecionado_para_fila=True, unidades_obtidas=0,
                            receita=0.0, tempo_esgotamento_ms=None))
    ctx = s.contexto_llm()
    assert ctx["ultima_observacao"]["tempo_esgotamento_ms"] == TEMPO_NA
    assert ctx["hipotese_ativa"]["defesa_provavel"] == "fila_pow_token"


def test_contexto_llm_mantem_o_numero_quando_ha_tempo_esgotamento(config):
    s = AgenteScalperAdaptativo(config)
    s.observar(obs_atacante(tempo_esgotamento_ms=200.0))
    assert s.contexto_llm()["ultima_observacao"]["tempo_esgotamento_ms"] == 200.0


def test_validar(config):
    s = AgenteScalperAdaptativo(config)

    def p(acao, intensidade):
        return PropostaAtaque(acao=acao, intensidade=intensidade, justificativa="x", hipotese_sobre_adversario="x")

    assert s.validar(p(T.PROXIES_DISTRIBUIDOS, 300))[0]
    assert s.validar(p(T.DESISTIR, 0))[0]
    assert not s.validar(p(T.DESISTIR, 5))[0]
    assert not s.validar(p(T.FLOOD_IP_UNICO, 0))[0]
    assert not s.validar(p(T.NAVEGADOR_HEADLESS, 601))[0]  # acima da intensidade máxima
    assert not s.validar(p(T.IDENTIDADES_REAIS, 200))[0]  # R$ 30.500 > orçamento de R$ 15.000
