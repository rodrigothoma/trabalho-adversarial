"""Monta os componentes da simulação (implementações reais ou stubs)."""

from __future__ import annotations

from .config import ConfigSimulacao
from .contratos import AgentePlataforma, AgenteScalper, Ambiente


def criar_componentes(
    config: ConfigSimulacao, usar_stubs: bool = False
) -> tuple[Ambiente, AgenteScalper, AgentePlataforma]:
    if usar_stubs:
        from .agentes.stubs import AmbienteStub, PlataformaStub, ScalperStub

        return AmbienteStub(config), ScalperStub(config), PlataformaStub(config)

    from .agentes.plataforma import AgentePlataformaAdaptativa
    from .agentes.scalper import AgenteScalperAdaptativo
    from .ambiente import AmbienteFlashSale

    return AmbienteFlashSale(config), AgenteScalperAdaptativo(config), AgentePlataformaAdaptativa(config)
