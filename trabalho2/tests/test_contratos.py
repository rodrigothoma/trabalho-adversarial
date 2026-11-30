"""Testes de CONTRATO (núcleo): valem para os stubs e para os módulos do grupo.

Se um módulo novo quebrar um destes testes, ele não respeita flashsale/contratos.py.
"""

from __future__ import annotations

import dataclasses

import pytest

from flashsale.contratos import (
    AgentePlataforma,
    AgenteScalper,
    Ambiente,
    DecisaoAtaque,
    DecisaoDefesa,
    ModoDefesa,
    ObservacaoAtacante,
    ObservacaoDefensor,
    PropostaAtaque,
    ResultadoRodada,
    TaticaAtaque,
)

from .conftest import ataque, defesa, obs_atacante, obs_defensor


def test_implementam_os_protocolos(componentes):
    amb, sc, pl = componentes
    assert isinstance(amb, Ambiente)
    assert isinstance(sc, AgenteScalper)
    assert isinstance(pl, AgentePlataforma)


@pytest.mark.parametrize("tatica", list(TaticaAtaque))
@pytest.mark.parametrize("modo", list(ModoDefesa))
def test_ambiente_nunca_vende_mais_que_o_estoque(componentes, config, tatica, modo):
    amb, _, _ = componentes
    r = amb.executar_rodada(1, ataque(tatica, config), defesa(modo, config))
    assert isinstance(r, ResultadoRodada)
    assert 0 <= r.vendidas <= r.estoque_inicial == config.estoque_por_rodada
    assert r.obs_atacante.unidades_obtidas == r.unidades_bots
    assert r.obs_defensor.modo_aplicado == modo
    assert r.obs_atacante.tatica_usada == tatica
    assert 0.0 <= r.indice_justica <= 1.0
    assert 0.0 <= r.atrito <= 1.0


def test_desistir_nao_gera_trafego_nem_custo(componentes, config):
    amb, _, _ = componentes
    r = amb.executar_rodada(1, ataque(TaticaAtaque.DESISTIR, config, 0), defesa(ModoDefesa.FIFO, config))
    assert r.unidades_bots == 0
    assert r.obs_atacante.custo == 0
    assert r.obs_atacante.requisicoes_enviadas == 0


def test_custo_do_scalper_segue_a_config(componentes, config):
    amb, _, _ = componentes
    t = TaticaAtaque.FLOOD_IP_UNICO
    r = amb.executar_rodada(1, ataque(t, config, 1000), defesa(ModoDefesa.FIFO, config))
    assert r.obs_atacante.custo == pytest.approx(config.custo_tatica(t, 1000))
    assert r.obs_atacante.receita == pytest.approx(r.unidades_bots * config.margem_por_unidade)


def test_observacoes_nao_vazam_a_verdade():
    """Observabilidade parcial: nenhuma observação pode ter o campo eh_bot nem o modo para o Scalper."""
    campos_a = {f.name for f in dataclasses.fields(ObservacaoAtacante)}
    campos_d = {f.name for f in dataclasses.fields(ObservacaoDefensor)}
    assert "eh_bot" not in campos_a | campos_d
    assert "modo_aplicado" not in campos_a


def test_ambiente_e_reprodutivel_com_a_mesma_seed(config):
    from flashsale.fabrica import criar_componentes

    a1, _, _ = criar_componentes(config)
    a2, _, _ = criar_componentes(config)
    args = (1, ataque(TaticaAtaque.PROXIES_DISTRIBUIDOS, config), defesa(ModoDefesa.RATE_LIMIT_IP, config))
    r1, r2 = a1.executar_rodada(*args), a2.executar_rodada(*args)
    assert (r1.unidades_humanos, r1.unidades_bots) == (r2.unidades_humanos, r2.unidades_bots)


def test_scalper_decide_observa_e_valida(componentes, config):
    _, sc, _ = componentes
    d0 = sc.decidir_por_regras()
    assert isinstance(d0, DecisaoAtaque)
    assert config.custo_tatica(d0.acao, d0.intensidade) <= config.orcamento_scalper_por_rodada
    sc.observar(obs_atacante())
    d1 = sc.decidir_por_regras()
    assert isinstance(d1, DecisaoAtaque) and d1.justificativa
    ok, _ = sc.validar(PropostaAtaque(acao=TaticaAtaque.IDENTIDADES_REAIS, intensidade=10_000,
                                      justificativa="x", hipotese_sobre_adversario="x"))
    assert not ok, "proposta acima do orçamento/intensidade máxima deve ser rejeitada"


def test_plataforma_decide_e_observa(componentes):
    _, _, pl = componentes
    d0 = pl.decidir_por_regras()
    assert isinstance(d0, DecisaoDefesa)
    pl.observar(obs_defensor())
    d1 = pl.decidir_por_regras()
    assert isinstance(d1, DecisaoDefesa) and d1.justificativa


@pytest.mark.parametrize("lado", [1, 2])
def test_interface_llm_dos_agentes(componentes, lado):
    agente = componentes[lado]
    instr = agente.instrucoes_llm()
    assert instr and all(isinstance(i, str) and i for i in instr)
    for f in agente.ferramentas_llm():
        assert callable(f) and f.__doc__, "tools do Agno precisam de docstring (vira a descrição da ferramenta)"
    import json

    json.dumps(__import__("flashsale.evidencias", fromlist=["serializar"]).serializar(agente.contexto_llm()))
