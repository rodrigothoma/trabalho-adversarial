"""Testes de ACEITE do Agente Plataforma (Gabriel).

Ficam pulados enquanto ``AgentePlataformaAdaptativa`` ainda for o stub.
"""

from __future__ import annotations

import pytest

from flashsale.agentes.plataforma import AgentePlataformaAdaptativa
from flashsale.contratos import ModoDefesa as M

from .conftest import eh_stub, obs_defensor


def nova(config):
    p = AgentePlataformaAdaptativa(config)
    if eh_stub(p):
        pytest.skip("AgentePlataformaAdaptativa ainda é o stub (tarefa do Gabriel)")
    return p


FLOOD = dict(total_requisicoes=2300, ips_distintos=301, concentracao_top_ip=0.87, contas_por_ip_max=50,
             fracao_datacenter=0.87, fracao_contas_novas=0.87, fracao_vendas_suspeitas=1.0, reclamacoes=250)
DISTRIBUIDO = dict(total_requisicoes=600, ips_distintos=600, concentracao_top_ip=0.002, contas_por_ip_max=1,
                   fracao_datacenter=0.0, fracao_contas_novas=0.5, fracao_vendas_suspeitas=0.7, reclamacoes=150)


def test_comeca_sem_friccao(config):
    """Sem evidência de ataque, a melhor resposta (B1 do T1) é o checkout direto."""
    assert nova(config).decidir_por_regras().acao == M.FIFO


def test_mantem_fifo_com_vendas_suspeitas_em_trafego_legitimo(config):
    p = nova(config)
    p.observar(obs_defensor(
        ips_distintos=270,
        concentracao_top_ip=3 / 300,
        contas_por_ip_max=3,
        fracao_contas_novas=0.10,
        fracao_vendas_suspeitas=0.28,
        reclamacoes=60,
    ))
    assert p.decidir_por_regras().acao == M.FIFO


def test_escala_diante_de_flood_concentrado(config):
    p = nova(config)
    p.observar(obs_defensor(**FLOOD))
    d = p.decidir_por_regras()
    assert d.acao.nivel > M.FIFO.nivel
    assert d.justificativa


def test_escala_alem_do_rate_limit_quando_o_trafego_se_distribui(config):
    p = nova(config)
    p.observar(obs_defensor(rodada=1, **FLOOD))
    p.observar(obs_defensor(rodada=2, modo_aplicado=M.RATE_LIMIT_IP, **DISTRIBUIDO))
    assert p.decidir_por_regras().acao.nivel > M.RATE_LIMIT_IP.nivel


def test_mantem_a_defesa_que_esta_funcionando(config):
    p = nova(config)
    p.observar(obs_defensor(rodada=1, **FLOOD))
    p.observar(obs_defensor(rodada=2, modo_aplicado=M.FILA_POW_TOKEN, fracao_vendas_suspeitas=0.03,
                            respostas_por_status={302: 300, 403: 290, 200: 100}, taxa_sucesso_desafio=0.3))
    assert p.decidir_por_regras().acao.nivel >= M.FILA_POW_TOKEN.nivel


def test_reduz_o_atrito_quando_a_ameaca_some(config):
    p = nova(config)
    p.observar(obs_defensor(rodada=1, **FLOOD))
    niveis = []
    for r in range(2, 7):
        modo = p.decidir_por_regras().acao
        niveis.append(modo.nivel)
        p.observar(obs_defensor(rodada=r, modo_aplicado=modo, reclamacoes=40,
                                custo_operacional=config.perfis_defesa[modo].custo_operacional))
    assert niveis[-1] < max(niveis), "depois de várias rodadas sem ameaça a defesa deve ser relaxada"


def test_expoe_a_ferramenta_avaliar_ameaca(config):
    p = nova(config)
    tools = {f.__name__: f for f in p.ferramentas_llm()}
    assert "avaliar_ameaca" in tools
    p.observar(obs_defensor(**FLOOD))
    tools["avaliar_ameaca"]()
