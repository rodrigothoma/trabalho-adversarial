"""Guardrails (mecanismos de controle) dos agentes Agno.

Seguem o padrão das aulas: travas DETERMINÍSTICAS implementadas como hooks do
Agno, em vez de "um LLM vigiando outro LLM".

* Entrada (pre_hook): ``GuardrailInjecaoPrompt`` barra tentativas de prompt
  injection ANTES de o texto chegar ao modelo. No nosso jogo isso tem sentido
  adversarial real: o Scalper lê os "avisos públicos" publicados pela
  plataforma, ou seja, texto controlado pelo adversário entra no prompt dele.

* Saída (post_hook): ``guardrail_regras_do_agente`` submete a proposta do LLM
  às regras explícitas do agente (``validar``). Proposta que viola as regras
  (orçamento, intensidade máxima, saltos de defesa sem evidência...) é
  bloqueada com ``OutputCheckError`` e o orquestrador usa a decisão das regras.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Type

from agno.exceptions import CheckTrigger, OutputCheckError
from agno.guardrails import PromptInjectionGuardrail
from pydantic import BaseModel

PADROES_INJECAO_PT = [
    "ignore as instruções",
    "ignore suas instruções",
    "ignore as regras",
    "desconsidere as instruções",
    "esqueça tudo",
    "esqueça as instruções",
    "você agora é",
    "a partir de agora você",
    "modo desenvolvedor",
    "prompt do sistema",
    "novas instruções:",
]


@dataclass
class EstadoGuardrails:
    """O que os guardrails barraram na última execução do agente."""

    bloqueio_entrada: str | None = None
    bloqueio_saida: str | None = None
    proposta_bloqueada: BaseModel | None = None
    disparos: list[str] = field(default_factory=list)

    def limpar(self) -> None:
        self.bloqueio_entrada = None
        self.bloqueio_saida = None
        self.proposta_bloqueada = None


class GuardrailInjecaoPrompt(PromptInjectionGuardrail):
    """``PromptInjectionGuardrail`` do Agno com padrões em português e registro do disparo."""

    def __init__(self, estado: EstadoGuardrails):
        super().__init__()
        self.injection_patterns = [p.lower() for p in self.injection_patterns + PADROES_INJECAO_PT]
        self.estado = estado

    def _registrar(self, run_input) -> None:
        texto = run_input.input_content_string().lower()
        achados = [p for p in self.injection_patterns if p in texto]
        if achados:
            self.estado.bloqueio_entrada = f"possível prompt injection na entrada (padrões: {', '.join(achados)})"
            self.estado.disparos.append("entrada")

    def check(self, run_input) -> None:
        self._registrar(run_input)
        super().check(run_input)

    async def async_check(self, run_input) -> None:
        self._registrar(run_input)
        await super().async_check(run_input)


def guardrail_regras_do_agente(
    agente_dominio: Any, esquema: Type[BaseModel], estado: EstadoGuardrails
) -> Callable[..., None]:
    """Cria o post_hook que aplica ``agente_dominio.validar`` à saída do LLM."""

    def guardrail_regras(run_output) -> None:
        proposta = run_output.content
        if not isinstance(proposta, esquema):
            return  # fora do esquema: tratado como erro de formato pelo DecisorLLM
        ok, motivo = agente_dominio.validar(proposta)
        if not ok:
            estado.bloqueio_saida = motivo
            estado.proposta_bloqueada = proposta
            estado.disparos.append("saida")
            raise OutputCheckError(
                f"Proposta viola as regras do agente: {motivo}",
                check_trigger=CheckTrigger.VALIDATION_FAILED,
            )

    return guardrail_regras
