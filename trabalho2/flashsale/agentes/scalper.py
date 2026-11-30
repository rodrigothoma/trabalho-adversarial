"""Agente Scalper (atacante) — operador de scalper bots.

RESPONSÁVEL: Artur (ver TAREFAS.md, seção "Artur — Agente Scalper").

Enquanto a implementação real não existe, ``AgenteScalperAdaptativo`` herda do
stub (sempre flood, não aprende). Substitua a classe inteira mantendo o nome e
os métodos do protocolo ``AgenteScalper`` em ``flashsale/contratos.py``.
"""

from __future__ import annotations

from .stubs import ScalperStub


class AgenteScalperAdaptativo(ScalperStub):  # TODO(Artur): substituir pela implementação real
    nome = "Scalper"
