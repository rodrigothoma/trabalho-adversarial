"""Implementações mínimas (stubs) dos três módulos.

Servem para o pipeline rodar de ponta a ponta antes dos módulos reais ficarem
prontos e como exemplo de como cumprir os contratos. Cada integrante substitui
o seu stub pela implementação real (ver README, seção 8):

    AmbienteStub   -> flashsale/ambiente/        (Rodrigo)
    ScalperStub    -> flashsale/agentes/scalper.py    (Artur)
    PlataformaStub -> flashsale/agentes/plataforma.py (Gabriel)

Os stubs NÃO adaptam nada: o Scalper sempre faz flood, a Plataforma sempre usa
FIFO e o ambiente ignora o modo de defesa. São propositalmente "burros".
"""

from __future__ import annotations

import random
from collections import Counter
from typing import Any, Callable

from ..config import ConfigSimulacao
from ..contratos import (
    Atendimento,
    DecisaoAtaque,
    DecisaoDefesa,
    ModoDefesa,
    ObservacaoAtacante,
    ObservacaoDefensor,
    PropostaAtaque,
    PropostaDefesa,
    Requisicao,
    RespostaHTTP,
    ResultadoRodada,
    TaticaAtaque,
)


# ---------------------------------------------------------------------------
# Ambiente
# ---------------------------------------------------------------------------


class AmbienteStub:
    """Checkout FIFO puro: ignora o modo de defesa e vende por ordem de chegada."""

    def __init__(self, config: ConfigSimulacao):
        self.config = config
        self.rng = random.Random(config.seed)

    def executar_rodada(self, rodada: int, ataque: DecisaoAtaque, defesa: DecisaoDefesa) -> ResultadoRodada:
        cfg = self.config
        reqs: list[Requisicao] = []

        for i in range(cfg.humanos_por_rodada):
            reqs.append(
                Requisicao(
                    id=len(reqs), conta=f"h{rodada}-{i}", cpf=f"cpf-h{rodada}-{i}",
                    ip=f"177.{i // 250}.{i % 250}.{rodada}", rede="residencial",
                    chegada_ms=self.rng.uniform(2000, 5000), executa_js=True,
                    prob_resolver_desafio=0.95, idade_conta_dias=self.rng.randint(30, 2000),
                    tem_2fa=True, eh_bot=False,
                )
            )

        n_bots = ataque.intensidade if ataque.acao != TaticaAtaque.DESISTIR else 0
        for i in range(n_bots):
            reqs.append(
                Requisicao(
                    id=len(reqs), conta=f"b{rodada}-{i % 50}", cpf=f"cpf-b-{i % 50}",
                    ip="45.10.0.1", rede="datacenter", chegada_ms=self.rng.uniform(5, 200),
                    executa_js=False, prob_resolver_desafio=0.0, idade_conta_dias=0,
                    tem_2fa=False, eh_bot=True,
                )
            )

        reqs.sort(key=lambda r: r.chegada_ms)
        estoque = cfg.estoque_por_rodada
        atendimentos: list[Atendimento] = []
        esgotou_em: float | None = None
        for r in reqs:
            if estoque > 0:
                estoque -= 1
                resp = RespostaHTTP(200, "pedido confirmado")
                if estoque == 0:
                    esgotou_em = r.chegada_ms
            else:
                resp = RespostaHTTP(409, "estoque esgotado")
            atendimentos.append(Atendimento(r, resp))

        bots = [a for a in atendimentos if a.requisicao.eh_bot]
        humanos = [a for a in atendimentos if not a.requisicao.eh_bot]
        un_bots = sum(a.resposta.comprou for a in bots)
        un_humanos = sum(a.resposta.comprou for a in humanos)

        obs_a = ObservacaoAtacante(
            rodada=rodada, tatica_usada=ataque.acao, intensidade=ataque.intensidade,
            requisicoes_enviadas=len(bots),
            respostas_por_status=dict(Counter(a.resposta.status for a in bots)),
            retry_after_visto=False, redirecionado_para_fila=False, avisos_publicos=[],
            unidades_obtidas=un_bots,
            custo=cfg.custo_tatica(ataque.acao, ataque.intensidade),
            receita=un_bots * cfg.margem_por_unidade,
            tempo_esgotamento_ms=esgotou_em,
        )

        por_ip = Counter(a.requisicao.ip for a in atendimentos)
        contas_por_ip: dict[str, set[str]] = {}
        for a in atendimentos:
            contas_por_ip.setdefault(a.requisicao.ip, set()).add(a.requisicao.conta)
        vendas = [a for a in atendimentos if a.resposta.comprou]
        suspeitas = [a for a in vendas if a.requisicao.rede == "datacenter" or a.requisicao.idade_conta_dias < 7]
        total = len(atendimentos)
        obs_d = ObservacaoDefensor(
            rodada=rodada, modo_aplicado=defesa.acao, total_requisicoes=total,
            ips_distintos=len(por_ip),
            concentracao_top_ip=max(por_ip.values()) / total if total else 0.0,
            contas_por_ip_max=max((len(c) for c in contas_por_ip.values()), default=0),
            fracao_datacenter=sum(a.requisicao.rede == "datacenter" for a in atendimentos) / total if total else 0.0,
            fracao_contas_novas=sum(a.requisicao.idade_conta_dias < 7 for a in atendimentos) / total if total else 0.0,
            respostas_por_status=dict(Counter(a.resposta.status for a in atendimentos)),
            taxa_sucesso_desafio=None, vendas=len(vendas),
            fracao_vendas_suspeitas=len(suspeitas) / len(vendas) if vendas else 0.0,
            reclamacoes=len(humanos) - un_humanos,
            tempo_esgotamento_ms=esgotou_em,
            custo_operacional=cfg.perfis_defesa[defesa.acao].custo_operacional,
        )

        return ResultadoRodada(
            rodada=rodada, ataque=ataque, defesa=defesa,
            estoque_inicial=cfg.estoque_por_rodada,
            unidades_humanos=un_humanos, unidades_bots=un_bots,
            humanos_participantes=len(humanos), humanos_bloqueados=0, humanos_desistentes=0,
            obs_atacante=obs_a, obs_defensor=obs_d,
            amostra_atendimentos=atendimentos[:3] + bots[-2:] + humanos[-2:],
        )


# ---------------------------------------------------------------------------
# Agentes
# ---------------------------------------------------------------------------


class ScalperStub:
    """Sempre faz flood a partir de um único IP. Não aprende nada."""

    nome = "Scalper (stub)"

    def __init__(self, config: ConfigSimulacao):
        self.config = config
        self.historico: list[ObservacaoAtacante] = []

    def observar(self, obs: ObservacaoAtacante) -> None:
        self.historico.append(obs)

    def decidir_por_regras(self) -> DecisaoAtaque:
        tatica = TaticaAtaque.FLOOD_IP_UNICO
        return DecisaoAtaque(
            acao=tatica,
            intensidade=self.config.custos_tatica[tatica].intensidade_padrao,
            justificativa="Stub: sempre flood (sem adaptação).",
            hipotese_sobre_adversario="Stub: nenhuma hipótese.",
        )

    def validar(self, proposta: PropostaAtaque) -> tuple[bool, str]:
        custo = self.config.custo_tatica(proposta.acao, proposta.intensidade)
        if custo > self.config.orcamento_scalper_por_rodada:
            return False, f"custo {custo:.0f} excede o orçamento {self.config.orcamento_scalper_por_rodada:.0f}"
        maximo = self.config.custos_tatica[proposta.acao].intensidade_maxima
        if proposta.intensidade > maximo:
            return False, f"intensidade {proposta.intensidade} acima do máximo {maximo}"
        return True, ""

    def contexto_llm(self) -> dict[str, Any]:
        return {"orcamento_por_rodada": self.config.orcamento_scalper_por_rodada}

    def instrucoes_llm(self) -> list[str]:
        return ["Você é um operador de scalper bots. Maximize o lucro de revenda."]

    def ferramentas_llm(self) -> list[Callable[..., Any]]:
        return []


class PlataformaStub:
    """Sempre usa FIFO. Não aprende nada."""

    nome = "Plataforma (stub)"

    def __init__(self, config: ConfigSimulacao):
        self.config = config
        self.historico: list[ObservacaoDefensor] = []

    def observar(self, obs: ObservacaoDefensor) -> None:
        self.historico.append(obs)

    def decidir_por_regras(self) -> DecisaoDefesa:
        return DecisaoDefesa(
            acao=ModoDefesa.FIFO,
            justificativa="Stub: sempre FIFO (sem adaptação).",
            hipotese_sobre_adversario="Stub: nenhuma hipótese.",
        )

    def validar(self, proposta: PropostaDefesa) -> tuple[bool, str]:
        return True, ""

    def contexto_llm(self) -> dict[str, Any]:
        return {}

    def instrucoes_llm(self) -> list[str]:
        return ["Você é o sistema de defesa de uma plataforma de e-commerce em uma flash sale."]

    def ferramentas_llm(self) -> list[Callable[..., Any]]:
        return []
