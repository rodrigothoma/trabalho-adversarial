"""Fixtures e fábricas de observações sintéticas usadas pelos testes."""

from __future__ import annotations

import pytest

from flashsale.agentes.stubs import AmbienteStub, PlataformaStub, ScalperStub
from flashsale.config import ConfigSimulacao
from flashsale.contratos import (
    DecisaoAtaque,
    DecisaoDefesa,
    ModoDefesa,
    ObservacaoAtacante,
    ObservacaoDefensor,
    TaticaAtaque,
)
from flashsale.fabrica import criar_componentes


def eh_stub(obj) -> bool:
    """Os testes de aceite de um módulo só rodam depois que o stub for substituído."""
    return isinstance(obj, (AmbienteStub, ScalperStub, PlataformaStub))


@pytest.fixture
def config() -> ConfigSimulacao:
    return ConfigSimulacao(seed=7, rodadas=3)


@pytest.fixture(params=["stubs", "modulos"])
def componentes(request, config):
    """Os testes de CONTRATO rodam contra os stubs e contra os módulos do grupo."""
    return criar_componentes(config, usar_stubs=request.param == "stubs")


def ataque(tatica: TaticaAtaque, config: ConfigSimulacao, intensidade: int | None = None) -> DecisaoAtaque:
    if intensidade is None:
        intensidade = config.custos_tatica[tatica].intensidade_padrao
    return DecisaoAtaque(acao=tatica, intensidade=intensidade, justificativa="teste", hipotese_sobre_adversario="teste")


def defesa(modo: ModoDefesa, config: ConfigSimulacao) -> DecisaoDefesa:
    return DecisaoDefesa(
        acao=modo, parametro=config.perfis_defesa[modo].parametro_padrao,
        justificativa="teste", hipotese_sobre_adversario="teste",
    )


def obs_atacante(**k) -> ObservacaoAtacante:
    base = dict(
        rodada=1, tatica_usada=TaticaAtaque.FLOOD_IP_UNICO, intensidade=2000, requisicoes_enviadas=2000,
        respostas_por_status={200: 100, 409: 1900}, retry_after_visto=False, redirecionado_para_fila=False,
        avisos_publicos=[], unidades_obtidas=100, custo=150.0, receita=70000.0, tempo_esgotamento_ms=200.0,
    )
    base.update(k)
    return ObservacaoAtacante(**base)


def obs_defensor(**k) -> ObservacaoDefensor:
    base = dict(
        rodada=1, modo_aplicado=ModoDefesa.FIFO, total_requisicoes=300, ips_distintos=300,
        concentracao_top_ip=0.003, contas_por_ip_max=1, fracao_datacenter=0.0, fracao_contas_novas=0.03,
        respostas_por_status={200: 100, 409: 200}, taxa_sucesso_desafio=None, vendas=100,
        fracao_vendas_suspeitas=0.02, reclamacoes=5, tempo_esgotamento_ms=4000.0, custo_operacional=0.0,
    )
    base.update(k)
    return ObservacaoDefensor(**base)
