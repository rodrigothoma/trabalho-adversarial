"""Integração com o framework Agno (agentes LLM).

Cada agente do domínio (Scalper e Plataforma) ganha um ``Agent`` do Agno que:
    * recebe as instruções do próprio agente (``instrucoes_llm``);
    * pode chamar as ferramentas Python do agente (``ferramentas_llm``);
    * devolve uma proposta estruturada (``output_schema`` = PropostaAtaque/PropostaDefesa).

O núcleo NÃO confia cegamente no LLM: a proposta passa pelo ``validar`` do
agente (regras explícitas). Se a chamada falhar ou a proposta for inválida, a
decisão das regras é usada e a origem fica registrada como ``llm->fallback``.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from typing import Any, Type

from pydantic import BaseModel

from .evidencias import serializar
from .guardrails import EstadoGuardrails, GuardrailInjecaoPrompt, guardrail_regras_do_agente

os.environ.setdefault("AGNO_TELEMETRY", "false")

MODELO_PADRAO = "groq:openai/gpt-oss-120b"
JANELA_HISTORICO = 3
"""Quantas rodadas anteriores entram no prompt (o plano gratuito do Groq limita tokens/minuto)."""


def especificacao_modelo() -> str:
    return os.getenv("MODELO_LLM", MODELO_PADRAO)


def llm_disponivel() -> tuple[bool, str]:
    """Indica se há chave configurada para o provedor escolhido."""
    spec = especificacao_modelo()
    provedor = spec.split(":", 1)[0]
    variaveis = {
        "groq": "GROQ_API_KEY",
        "openai": "OPENAI_API_KEY",
        "google": "GOOGLE_API_KEY",
        "anthropic": "ANTHROPIC_API_KEY",
    }
    var = variaveis.get(provedor)
    if var and not os.getenv(var):
        return False, f"variável {var} não definida (modelo {spec})"
    return True, spec


def construir_modelo(spec: str | None = None):
    """Cria o modelo Agno a partir de "provedor:id" (padrão: Groq)."""
    spec = spec or especificacao_modelo()
    provedor, _, model_id = spec.partition(":")
    if provedor == "groq":
        from agno.models.groq import Groq

        return Groq(id=model_id or "openai/gpt-oss-120b", temperature=0.4)
    # Demais provedores: deixa o próprio Agno resolver a string.
    from agno.models.utils import get_model

    return get_model(spec)


@dataclass
class RespostaLLM:
    proposta: BaseModel | None
    erro: str | None
    texto_bruto: str | None
    ferramentas_chamadas: list[str]
    bloqueio_guardrail: str | None = None
    """Preenchido quando um guardrail (entrada ou saída) barrou a execução."""
    proposta_bloqueada: BaseModel | None = None


class DecisorLLM:
    """Envolve um ``agno.agent.Agent`` para um dos agentes do domínio."""

    def __init__(self, agente_dominio: Any, esquema: Type[BaseModel], papel: str):
        from agno.agent import Agent

        self.esquema = esquema
        self.papel = papel
        self.agente_dominio = agente_dominio
        ferramentas = agente_dominio.ferramentas_llm() or None
        # O Groq não aceita "JSON mode" junto com tool calling na mesma requisição.
        # Com ferramentas, o agente raciocina livremente (chamando as tools) e um
        # parser_model converte a resposta final para o output_schema.
        extras: dict[str, Any] = {"parser_model": construir_modelo()} if ferramentas else {}
        # Mecanismos de controle (guardrails determinísticos via hooks do Agno).
        self.guardrails = EstadoGuardrails()
        self.agent = Agent(
            name=agente_dominio.nome,
            model=construir_modelo(),
            description=f"Você controla o agente '{agente_dominio.nome}' em uma simulação adversarial de flash sale.",
            instructions=agente_dominio.instrucoes_llm()
            + [
                "Responda SOMENTE com o objeto estruturado pedido, em português.",
                "A justificativa deve citar números concretos das observações das rodadas anteriores.",
            ],
            tools=ferramentas,
            output_schema=esquema,
            tool_call_limit=8,
            pre_hooks=[GuardrailInjecaoPrompt(self.guardrails)],
            post_hooks=[guardrail_regras_do_agente(agente_dominio, esquema, self.guardrails)],
            retries=2,
            delay_between_retries=8,
            exponential_backoff=True,
            telemetry=False,
            debug_mode=os.getenv("AGNO_DEBUG", "").lower() in ("1", "true"),
            **extras,
        )

    def montar_prompt(self, rodada: int, historico: list[dict[str, Any]]) -> str:
        contexto = serializar(self.agente_dominio.contexto_llm())
        historico = historico[-JANELA_HISTORICO:]
        return (
            f"Rodada a decidir: {rodada}.\n\n"
            f"Seu estado interno (memória/crenças/restrições):\n{json.dumps(contexto, ensure_ascii=False, indent=2)}\n\n"
            f"Histórico das rodadas anteriores (somente o que você consegue observar):\n"
            f"{json.dumps(historico, ensure_ascii=False, indent=2) if historico else 'nenhuma rodada ainda.'}\n\n"
            f"Decida sua ação para a rodada {rodada}."
        )

    def propor(self, rodada: int, historico: list[dict[str, Any]]) -> RespostaLLM:
        prompt = self.montar_prompt(rodada, historico)
        self.guardrails.limpar()
        try:
            saida = self.agent.run(prompt)
        except Exception as exc:  # rede, cota, chave inválida...
            return RespostaLLM(None, f"{type(exc).__name__}: {exc}", None, [])

        ferramentas = [t.tool_name for t in (getattr(saida, "tools", None) or []) if getattr(t, "tool_name", None)]
        conteudo = saida.content
        status = getattr(getattr(saida, "status", None), "value", "")
        if status == "ERROR":  # o Agno não lança exceção: devolve o erro no conteúdo
            g = self.guardrails
            if g.bloqueio_entrada:
                return RespostaLLM(None, f"guardrail de entrada: {g.bloqueio_entrada}", None, ferramentas,
                                   bloqueio_guardrail=f"entrada: {g.bloqueio_entrada}")
            if g.bloqueio_saida:
                return RespostaLLM(None, f"guardrail de saída: {g.bloqueio_saida}", None, ferramentas,
                                   bloqueio_guardrail=f"saída: {g.bloqueio_saida}", proposta_bloqueada=g.proposta_bloqueada)
            return RespostaLLM(None, f"erro do provedor LLM: {str(conteudo)[:300]}", None, ferramentas)
        if isinstance(conteudo, self.esquema):
            return RespostaLLM(conteudo, None, conteudo.model_dump_json(), ferramentas)
        texto = conteudo if isinstance(conteudo, str) else json.dumps(serializar(conteudo), ensure_ascii=False)
        try:
            return RespostaLLM(self.esquema.model_validate_json(texto), None, texto, ferramentas)
        except Exception as exc:
            return RespostaLLM(None, f"resposta fora do esquema: {exc}", texto, ferramentas)
