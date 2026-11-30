"""Agente Plataforma (defensora) — mecanismo de fila e defesa do checkout.

RESPONSÁVEL: Gabriel (ver TAREFAS.md, seção "Gabriel — Agente Plataforma").

Enquanto a implementação real não existe, ``AgentePlataformaAdaptativa`` herda
do stub (sempre FIFO, não aprende). Substitua a classe inteira mantendo o nome
e os métodos do protocolo ``AgentePlataforma`` em ``flashsale/contratos.py``.
"""

from __future__ import annotations

from .stubs import PlataformaStub


class AgentePlataformaAdaptativa(PlataformaStub):  # TODO(Gabriel): substituir pela implementação real
    nome = "Plataforma"
