"""Testes de ACEITE do Agente Scalper (Artur).

Ficam pulados enquanto ``AgenteScalperAdaptativo`` ainda for o stub. As
observações são sintéticas: testam as REGRAS de decisão isoladamente do ambiente.
"""

from __future__ import annotations

import inspect

import pytest

from flashsale.agentes.scalper import AgenteScalperAdaptativo
from flashsale.config import ConfigSimulacao
from flashsale.contratos import TaticaAtaque as T

from .conftest import eh_stub, obs_atacante


def novo(config):
    s = AgenteScalperAdaptativo(config)
    if eh_stub(s):
        pytest.skip("AgenteScalperAdaptativo ainda é o stub (tarefa do Artur)")
    return s


def test_primeira_rodada_explora_a_velocidade_do_fifo(config):
    """Sem informação, a tática mais barata e dominante (A1 do T1) é o flood."""
    assert novo(config).decidir_por_regras().acao == T.FLOOD_IP_UNICO


def test_mantem_a_tatica_quando_ela_da_lucro(config):
    s = novo(config)
    s.observar(obs_atacante())  # flood: 100 unidades, lucro alto
    assert s.decidir_por_regras().acao == T.FLOOD_IP_UNICO


def test_muda_de_tatica_apos_bloqueio_por_ip(config):
    s = novo(config)
    s.observar(obs_atacante(respostas_por_status={429: 1990, 200: 2, 409: 8}, retry_after_visto=True,
                            unidades_obtidas=2, receita=2 * config.margem_por_unidade))
    d = s.decidir_por_regras()
    assert d.acao not in (T.FLOOD_IP_UNICO, T.DESISTIR)
    assert "429" in d.justificativa or "IP" in d.justificativa, "a justificativa deve citar o sinal observado"


def test_responde_a_fila_com_automacao_de_navegador(config):
    s = novo(config)
    s.observar(obs_atacante(rodada=1, tatica_usada=T.FLOOD_IP_UNICO, respostas_por_status={429: 1995, 200: 5},
                            retry_after_visto=True, unidades_obtidas=5, receita=5 * config.margem_por_unidade))
    s.observar(obs_atacante(rodada=2, tatica_usada=T.PROXIES_DISTRIBUIDOS, intensidade=300, requisicoes_enviadas=300,
                            respostas_por_status={302: 150, 403: 148, 200: 2}, redirecionado_para_fila=True,
                            unidades_obtidas=2, custo=config.custo_tatica(T.PROXIES_DISTRIBUIDOS, 300),
                            receita=2 * config.margem_por_unidade))
    assert s.decidir_por_regras().acao == T.NAVEGADOR_HEADLESS


def test_desiste_quando_nada_compensa(config):
    cfg = ConfigSimulacao(seed=config.seed, preco_promocional=500, preco_revenda=505)  # margem de R$ 5
    s = novo(cfg)
    s.observar(obs_atacante(respostas_por_status={429: 1990, 200: 10}, retry_after_visto=True,
                            unidades_obtidas=10, receita=10 * cfg.margem_por_unidade))
    decisoes = []
    for r in range(2, 7):
        d = s.decidir_por_regras()
        decisoes.append(d.acao)
        custo = cfg.custo_tatica(d.acao, d.intensidade)
        s.observar(obs_atacante(rodada=r, tatica_usada=d.acao, intensidade=d.intensidade,
                                requisicoes_enviadas=d.intensidade, respostas_por_status={403: d.intensidade},
                                unidades_obtidas=0, custo=custo, receita=0.0))
    assert T.DESISTIR in decisoes


def test_respeita_o_orcamento(config):
    s = novo(config)
    d = s.decidir_por_regras()
    assert config.custo_tatica(d.acao, d.intensidade) <= config.orcamento_scalper_por_rodada


def test_expoe_a_ferramenta_estimar_lucro(config):
    s = novo(config)
    tools = {f.__name__: f for f in s.ferramentas_llm()}
    assert "estimar_lucro" in tools
    assert "tatica" in inspect.signature(tools["estimar_lucro"]).parameters
    tools["estimar_lucro"](tatica="proxies_distribuidos")
