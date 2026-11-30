"""Teste de ACEITE da integração: a interação adversarial completa.

Só roda quando os três módulos reais existirem. É a evidência automatizada de
que (1) há adaptação dos dois lados e (2) ela depende do adversário
(contrafactual com a plataforma estática).
"""

from __future__ import annotations

import pytest

from flashsale.__main__ import executar
from flashsale.config import ConfigSimulacao
from flashsale.contratos import ModoDefesa, TaticaAtaque
from flashsale.fabrica import criar_componentes
from flashsale.orquestrador import OpcoesExecucao

from .conftest import eh_stub


@pytest.fixture(autouse=True)
def _exige_modulos_reais():
    if any(eh_stub(c) for c in criar_componentes(ConfigSimulacao())):
        pytest.skip("algum módulo ainda é stub")


def test_os_dois_lados_se_adaptam_e_a_justica_melhora(tmp_path):
    ex = executar(ConfigSimulacao(rodadas=5), OpcoesExecucao(), "integ", pasta_base=tmp_path, silencioso=True)
    rs = ex.resultados
    assert len({r.ataque.acao for r in rs}) >= 3, "o Scalper deveria trocar de tática ao menos duas vezes"
    assert len({r.defesa.acao for r in rs}) >= 3, "a Plataforma deveria trocar de defesa ao menos duas vezes"
    assert rs[-1].indice_justica > rs[0].indice_justica


def test_sem_pressao_defensiva_o_scalper_nao_muda(tmp_path):
    ex = executar(ConfigSimulacao(rodadas=4), OpcoesExecucao(defensor_estatico=ModoDefesa.FIFO), "fifo",
                  pasta_base=tmp_path, silencioso=True)
    assert {r.ataque.acao for r in ex.resultados} == {TaticaAtaque.FLOOD_IP_UNICO}
