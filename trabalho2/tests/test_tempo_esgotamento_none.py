"""tempo_esgotamento_ms é None na fila e no sorteio (a alocação não depende da
ordem de chegada). Relatório, resumo, evidências e gráfico não podem quebrar
com isso, e o valor não pode virar 0."""

from __future__ import annotations

import json

import pytest

from flashsale.__main__ import executar
from flashsale.config import ConfigSimulacao
from flashsale.contratos import ModoDefesa
from flashsale.evidencias import serializar
from flashsale.orquestrador import OpcoesExecucao

from .conftest import obs_atacante, obs_defensor


@pytest.mark.parametrize("modo", [ModoDefesa.FILA_POW_TOKEN, ModoDefesa.SORTEIO_IDENTIDADE])
def test_execucao_com_tempo_esgotamento_none_gera_relatorio(tmp_path, modo):
    ex = executar(ConfigSimulacao(rodadas=3), OpcoesExecucao(defensor_estatico=modo), "none",
                  pasta_base=tmp_path, silencioso=True)
    for r in ex.resultados:
        assert r.obs_atacante.tempo_esgotamento_ms is None
        assert r.obs_defensor.tempo_esgotamento_ms is None
    for arquivo in ("relatorio.md", "evolucao.png", "resumo.json", "eventos.jsonl"):
        assert (ex.pasta / arquivo).exists()
    # Nas evidências o campo continua ausente (null), sem virar 0.
    eventos = [json.loads(l) for l in (ex.pasta / "eventos.jsonl").read_text(encoding="utf-8").splitlines()]
    obs = [e for e in eventos if e["etapa"] == "observacao"]
    assert obs and all(e["dados"]["tempo_esgotamento_ms"] is None for e in obs)


def test_serializacao_mantem_none():
    assert serializar(obs_atacante(tempo_esgotamento_ms=None))["tempo_esgotamento_ms"] is None
    assert serializar(obs_defensor(tempo_esgotamento_ms=None))["tempo_esgotamento_ms"] is None
