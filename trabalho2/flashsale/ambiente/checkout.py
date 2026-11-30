"""Checkout da flash sale — ``POST /api/v1/checkout/orders`` simulado.

RESPONSÁVEL: Rodrigo (ver TAREFAS.md, seção "Rodrigo — Ambiente/Checkout").

Enquanto a implementação real não existe, ``AmbienteFlashSale`` herda do stub
(FIFO puro, ignora a defesa). Substitua a classe inteira mantendo o nome e o
método ``executar_rodada`` definido em ``flashsale/contratos.py``.
"""

from __future__ import annotations

from ..agentes.stubs import AmbienteStub


class AmbienteFlashSale(AmbienteStub):  # TODO(Rodrigo): substituir pela implementação real
    pass
