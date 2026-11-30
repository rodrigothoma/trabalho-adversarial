"""Contratos do simulador adversarial de Flash Sale.

Este módulo é o "acordo" entre o núcleo (orquestrador) e os módulos de cada
integrante (ambiente, agente Scalper e agente Plataforma). Ninguém deve
importar detalhes internos de outro módulo: toda comunicação passa pelos tipos
definidos aqui.

Vocabulário (mesmo do Trabalho 1):
    * Scalper (atacante)  -> escolhe uma ``TaticaAtaque`` por rodada.
    * Plataforma (defensora) -> escolhe um ``ModoDefesa`` por rodada.
    * Ambiente -> o checkout ``POST /api/v1/checkout/orders`` simulado.

Princípio de observabilidade parcial:
    * O Scalper NUNCA vê o modo de defesa diretamente; apenas as respostas HTTP
      das próprias requisições, avisos públicos e os próprios resultados.
    * A Plataforma NUNCA vê quem é bot de verdade (``Requisicao.eh_bot``);
      apenas telemetria agregada do tráfego.
    * A verdade (``eh_bot``) só é usada para métricas e para o relatório.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Callable, Literal, Protocol, runtime_checkable

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Espaço de ações
# ---------------------------------------------------------------------------


class TaticaAtaque(str, Enum):
    """Ações disponíveis para o Scalper (atacante)."""

    FLOOD_IP_UNICO = "flood_ip_unico"
    """Muitas requisições concorrentes a partir de um único servidor/VPS (datacenter)."""

    PROXIES_DISTRIBUIDOS = "proxies_distribuidos"
    """Requisições espalhadas por proxies residenciais e várias contas novas."""

    NAVEGADOR_HEADLESS = "navegador_headless"
    """Navegadores automatizados (Playwright) que executam JS e pagam solvers de desafio."""

    IDENTIDADES_REAIS = "identidades_reais"
    """Contas de terceiros com CPF/telefone reais e humano no loop (2FA)."""

    DESISTIR = "desistir"
    """Não participa da rodada (custo zero, lucro zero)."""

    @property
    def descricao(self) -> str:
        return _DESCRICAO_TATICA[self]


_DESCRICAO_TATICA = {
    TaticaAtaque.FLOOD_IP_UNICO: "Flood concorrente a partir de um único IP de datacenter",
    TaticaAtaque.PROXIES_DISTRIBUIDOS: "Requisições distribuídas por proxies residenciais e contas novas",
    TaticaAtaque.NAVEGADOR_HEADLESS: "Navegadores headless que executam JS e resolvem desafios via solver",
    TaticaAtaque.IDENTIDADES_REAIS: "Contas de terceiros com CPF/telefone reais e humano no loop",
    TaticaAtaque.DESISTIR: "Não participa da rodada",
}


class ModoDefesa(str, Enum):
    """Modos de defesa da Plataforma (os DEFENSE_MODE 0–3 da Seção 4 do T1)."""

    FIFO = "fifo"
    """Modo 0 — checkout direto por ordem de chegada, sem proteção."""

    RATE_LIMIT_IP = "rate_limit_ip"
    """Modo 1 — limite de requisições por IP (token bucket). Excesso recebe HTTP 429."""

    FILA_POW_TOKEN = "fila_pow_token"
    """Modo 2 — sala de espera + Proof-of-Work + token assinado. Sem token: 302/403."""

    SORTEIO_IDENTIDADE = "sorteio_identidade"
    """Modo 3 — janela de inscrição, sorteio ponderado por histórico, 1 un./CPF e 2FA."""

    @property
    def nivel(self) -> int:
        return list(ModoDefesa).index(self)

    @property
    def descricao(self) -> str:
        return _DESCRICAO_MODO[self]


_DESCRICAO_MODO = {
    ModoDefesa.FIFO: "Checkout direto por ordem de chegada (sem proteção)",
    ModoDefesa.RATE_LIMIT_IP: "Rate limiting por IP (HTTP 429 + Retry-After)",
    ModoDefesa.FILA_POW_TOKEN: "Sala de espera + Proof-of-Work + token assinado",
    ModoDefesa.SORTEIO_IDENTIDADE: "Sorteio ponderado por histórico + 1 un./CPF + 2FA",
}


# ---------------------------------------------------------------------------
# Decisões dos agentes (também são o output_schema dos agentes Agno)
# ---------------------------------------------------------------------------

FonteDecisao = Literal["regras", "llm", "llm->fallback", "estatica"]


class PropostaAtaque(BaseModel):
    """Formato de resposta que o LLM do Scalper deve devolver."""

    acao: TaticaAtaque = Field(description="Tática a usar na PRÓXIMA rodada.")
    intensidade: int = Field(
        default=0,
        ge=0,
        description="Quantidade de bots/contas/identidades a mobilizar (0 se desistir).",
    )
    justificativa: str = Field(description="Por que esta tática, citando o que foi observado.")
    hipotese_sobre_adversario: str = Field(
        description="O que você acredita que a plataforma está fazendo, inferido das respostas."
    )


class PropostaDefesa(BaseModel):
    """Formato de resposta que o LLM da Plataforma deve devolver."""

    acao: ModoDefesa = Field(description="Modo de defesa a aplicar na PRÓXIMA rodada.")
    parametro: int = Field(
        default=0,
        ge=0,
        description=(
            "Parâmetro do modo (ex.: limite de requisições por IP no rate limit, "
            "dificuldade do PoW). 0 = usar o padrão do modo."
        ),
    )
    justificativa: str = Field(description="Por que este modo, citando a telemetria observada.")
    hipotese_sobre_adversario: str = Field(
        description="O que você acredita que o atacante está fazendo, inferido da telemetria."
    )


class DecisaoAtaque(PropostaAtaque):
    """Decisão final do Scalper, já validada, com a origem registrada."""

    fonte: FonteDecisao = "regras"
    observacao_validacao: str = ""


class DecisaoDefesa(PropostaDefesa):
    """Decisão final da Plataforma, já validada, com a origem registrada."""

    fonte: FonteDecisao = "regras"
    observacao_validacao: str = ""


# ---------------------------------------------------------------------------
# Tráfego simulado
# ---------------------------------------------------------------------------

TipoRede = Literal["residencial", "datacenter", "movel"]


@dataclass
class Requisicao:
    """Uma tentativa de compra em ``POST /api/v1/checkout/orders``."""

    id: int
    conta: str
    cpf: str
    ip: str
    rede: TipoRede
    chegada_ms: float
    executa_js: bool
    prob_resolver_desafio: float
    idade_conta_dias: int
    tem_2fa: bool
    eh_bot: bool  # VERDADE OCULTA — não pode aparecer em nenhuma observação


@dataclass
class RespostaHTTP:
    """Resposta simulada do checkout.

    Status usados no protótipo:
        200 compra confirmada | 202 inscrito no sorteio (não sorteado)
        302 redirecionado para a sala de espera | 401 falhou no 2FA
        403 token/desafio inválido | 409 estoque esgotado | 429 rate limit
    """

    status: int
    motivo: str = ""
    headers: dict[str, str] = field(default_factory=dict)

    @property
    def comprou(self) -> bool:
        return self.status == 200


@dataclass
class Atendimento:
    """Par requisição/resposta processado pelo pipeline de defesa."""

    requisicao: Requisicao
    resposta: RespostaHTTP


# ---------------------------------------------------------------------------
# Observações parciais
# ---------------------------------------------------------------------------


@dataclass
class ObservacaoAtacante:
    """O que o Scalper consegue ver ao fim de uma rodada (só sinais externos)."""

    rodada: int
    tatica_usada: TaticaAtaque
    intensidade: int
    requisicoes_enviadas: int
    respostas_por_status: dict[int, int]
    retry_after_visto: bool
    redirecionado_para_fila: bool
    avisos_publicos: list[str]
    unidades_obtidas: int
    custo: float
    receita: float
    tempo_esgotamento_ms: float | None

    @property
    def lucro(self) -> float:
        return self.receita - self.custo

    @property
    def taxa_sucesso(self) -> float:
        return self.unidades_obtidas / self.requisicoes_enviadas if self.requisicoes_enviadas else 0.0


@dataclass
class ObservacaoDefensor:
    """Telemetria que a Plataforma vê ao fim de uma rodada (sem saber quem é bot)."""

    rodada: int
    modo_aplicado: ModoDefesa
    total_requisicoes: int
    ips_distintos: int
    concentracao_top_ip: float
    """Fração das requisições vindas do IP mais ativo (0–1)."""
    contas_por_ip_max: int
    fracao_datacenter: float
    fracao_contas_novas: float
    """Fração das requisições feitas por contas com menos de 7 dias."""
    respostas_por_status: dict[int, int]
    taxa_sucesso_desafio: float | None
    """Fração de desafios (PoW/CAPTCHA) resolvidos; None se o modo não aplica desafio."""
    vendas: int
    fracao_vendas_suspeitas: float
    """Fração das vendas para contas novas, de datacenter ou de IPs compartilhados."""
    reclamacoes: int
    """Reclamações de clientes (proxy ruidoso de clientes legítimos frustrados)."""
    tempo_esgotamento_ms: float | None
    custo_operacional: float


# ---------------------------------------------------------------------------
# Resultado da rodada (inclui a verdade, usada só para métricas)
# ---------------------------------------------------------------------------


@dataclass
class ResultadoRodada:
    rodada: int
    ataque: DecisaoAtaque
    defesa: DecisaoDefesa
    estoque_inicial: int
    unidades_humanos: int
    unidades_bots: int
    humanos_participantes: int
    humanos_bloqueados: int
    """Falsos positivos: humanos barrados pela defesa (429/403/401)."""
    humanos_desistentes: int
    """Humanos que abandonaram por atrito (fila longa, desafio, 2FA)."""
    obs_atacante: ObservacaoAtacante
    obs_defensor: ObservacaoDefensor
    amostra_atendimentos: list[Atendimento] = field(default_factory=list)
    """Algumas requisições/respostas de exemplo para as evidências (opcional)."""

    @property
    def vendidas(self) -> int:
        return self.unidades_humanos + self.unidades_bots

    @property
    def indice_justica(self) -> float:
        """Fração das unidades vendidas que foram para clientes legítimos (0–1)."""
        return self.unidades_humanos / self.vendidas if self.vendidas else 1.0

    @property
    def lucro_scalper(self) -> float:
        return self.obs_atacante.lucro

    @property
    def custo_plataforma(self) -> float:
        return self.obs_defensor.custo_operacional

    @property
    def atrito(self) -> float:
        """Fração de humanos prejudicados pela defesa (bloqueados ou desistentes)."""
        if not self.humanos_participantes:
            return 0.0
        return (self.humanos_bloqueados + self.humanos_desistentes) / self.humanos_participantes


# ---------------------------------------------------------------------------
# Protocolos que cada módulo implementa
# ---------------------------------------------------------------------------


@runtime_checkable
class Ambiente(Protocol):
    """Checkout da flash sale (módulo ``flashsale/ambiente``)."""

    def executar_rodada(
        self, rodada: int, ataque: DecisaoAtaque, defesa: DecisaoDefesa
    ) -> ResultadoRodada:
        """Gera o tráfego (humanos + bots da tática), aplica a defesa, aloca o
        estoque sem overselling e devolve o resultado com as duas observações."""
        ...


@runtime_checkable
class AgenteScalper(Protocol):
    """Agente atacante (módulo ``flashsale/agentes/scalper.py``)."""

    nome: str

    def observar(self, obs: ObservacaoAtacante) -> None:
        """Recebe a observação da rodada e atualiza a memória/crenças internas."""
        ...

    def decidir_por_regras(self) -> DecisaoAtaque:
        """Regras de decisão explícitas: escolhe a tática da próxima rodada."""
        ...

    def validar(self, proposta: PropostaAtaque) -> tuple[bool, str]:
        """Confere se uma proposta (ex.: vinda do LLM) respeita as restrições do agente."""
        ...

    def contexto_llm(self) -> dict[str, Any]:
        """Estado interno relevante (crenças, orçamento, histórico) para o prompt do LLM."""
        ...

    def instrucoes_llm(self) -> list[str]:
        """Instruções (system prompt) do Agent Agno deste agente."""
        ...

    def ferramentas_llm(self) -> list[Callable[..., Any]]:
        """Funções Python expostas como tools ao Agent Agno."""
        ...


@runtime_checkable
class AgentePlataforma(Protocol):
    """Agente defensor (módulo ``flashsale/agentes/plataforma.py``)."""

    nome: str

    def observar(self, obs: ObservacaoDefensor) -> None: ...

    def decidir_por_regras(self) -> DecisaoDefesa: ...

    def validar(self, proposta: PropostaDefesa) -> tuple[bool, str]: ...

    def contexto_llm(self) -> dict[str, Any]: ...

    def instrucoes_llm(self) -> list[str]: ...

    def ferramentas_llm(self) -> list[Callable[..., Any]]: ...
