"""Checkout da flash sale — ``POST /api/v1/checkout/orders`` simulado."""

from __future__ import annotations

import random
from collections import Counter

from ..config import ConfigSimulacao
from ..contratos import (
    Atendimento,
    DecisaoAtaque,
    DecisaoDefesa,
    ObservacaoAtacante,
    ObservacaoDefensor,
    ResultadoRodada,
)
from .defesas import executar_pipeline_defesa
from .populacao import gerar_bots, gerar_humanos


class AmbienteFlashSale:
    """Ambiente simulado da disputa no endpoint de checkout da flash sale."""

    def __init__(self, config: ConfigSimulacao):
        self.config = config
        self.rng = random.Random(config.seed)

    def executar_rodada(
        self,
        rodada: int,
        ataque: DecisaoAtaque,
        defesa: DecisaoDefesa,
    ) -> ResultadoRodada:
        cfg = self.config
        perfil = cfg.perfis_defesa[defesa.acao]

        # Os clientes legítimos usam um gerador próprio por rodada (seed + rodada),
        # independente do self.rng: assim a população da rodada N é a mesma
        # qualquer que tenha sido a tática do Scalper nas rodadas anteriores, e os
        # contrafactuais (--defensor-estatico/--atacante-estatico) comparam as
        # mesmas pessoas. A desistência usa o mesmo gerador, então um cliente que
        # desiste num modo com pouco atrito também desiste num modo com mais atrito.
        rng_humanos = random.Random(f"{cfg.seed}-humanos-{rodada}")
        humanos_gerados = gerar_humanos(cfg.humanos_por_rodada, rodada, rng_humanos)
        humanos_ativos = []
        humanos_desistentes = 0
        for req in humanos_gerados:
            if rng_humanos.random() < perfil.prob_desistencia_humano:
                humanos_desistentes += 1
            else:
                humanos_ativos.append(req)

        bots = gerar_bots(
            ataque.acao,
            ataque.intensidade,
            rodada,
            self.rng,
            id_inicial=len(humanos_gerados),
        )

        reqs = humanos_ativos + bots
        parametro = defesa.parametro if defesa.parametro > 0 else perfil.parametro_padrao
        res = executar_pipeline_defesa(
            defesa.acao,
            reqs,
            cfg.estoque_por_rodada,
            parametro,
            self.rng,
        )

        atendimentos = res.atendimentos
        atend_bots = [a for a in atendimentos if a.requisicao.eh_bot]
        atend_humanos = [a for a in atendimentos if not a.requisicao.eh_bot]

        unidades_bots = sum(a.resposta.comprou for a in atend_bots)
        unidades_humanos = sum(a.resposta.comprou for a in atend_humanos)
        humanos_bloqueados = sum(
            1 for a in atend_humanos if a.resposta.status in (429, 403, 401)
        )

        obs_atacante = ObservacaoAtacante(
            rodada=rodada,
            tatica_usada=ataque.acao,
            intensidade=ataque.intensidade,
            requisicoes_enviadas=len(atend_bots),
            respostas_por_status=dict(Counter(a.resposta.status for a in atend_bots)),
            retry_after_visto=any("Retry-After" in a.resposta.headers for a in atend_bots),
            redirecionado_para_fila=any(a.resposta.status == 302 for a in atend_bots),
            avisos_publicos=list(res.avisos_publicos),
            unidades_obtidas=unidades_bots,
            custo=cfg.custo_tatica(ataque.acao, ataque.intensidade),
            receita=unidades_bots * cfg.margem_por_unidade,
            tempo_esgotamento_ms=res.tempo_esgotamento_ms,
        )

        # Telemetria agregada da plataforma (nunca consulta Requisicao.eh_bot)
        total = len(atendimentos)
        por_ip = Counter(a.requisicao.ip for a in atendimentos)
        contas_por_ip: dict[str, set[str]] = {}
        for a in atendimentos:
            contas_por_ip.setdefault(a.requisicao.ip, set()).add(a.requisicao.conta)

        vendas = [a for a in atendimentos if a.resposta.comprou]
        suspeitas = [
            a
            for a in vendas
            if a.requisicao.rede == "datacenter"
            or a.requisicao.idade_conta_dias < 7
            or por_ip[a.requisicao.ip] > 1
        ]

        frustrados = humanos_bloqueados + humanos_desistentes + sum(
            1 for a in atend_humanos if a.resposta.status in (409, 202)
        )
        reclamacoes = max(0, round(0.30 * frustrados) + self.rng.randint(-2, 2)) if frustrados else 0

        obs_defensor = ObservacaoDefensor(
            rodada=rodada,
            modo_aplicado=defesa.acao,
            total_requisicoes=total,
            ips_distintos=len(por_ip),
            concentracao_top_ip=max(por_ip.values()) / total if total else 0.0,
            contas_por_ip_max=max((len(c) for c in contas_por_ip.values()), default=0),
            fracao_datacenter=(
                sum(a.requisicao.rede == "datacenter" for a in atendimentos) / total
                if total
                else 0.0
            ),
            fracao_contas_novas=(
                sum(a.requisicao.idade_conta_dias < 7 for a in atendimentos) / total
                if total
                else 0.0
            ),
            respostas_por_status=dict(Counter(a.resposta.status for a in atendimentos)),
            taxa_sucesso_desafio=res.taxa_sucesso_desafio,
            vendas=len(vendas),
            fracao_vendas_suspeitas=len(suspeitas) / len(vendas) if vendas else 0.0,
            reclamacoes=reclamacoes,
            tempo_esgotamento_ms=res.tempo_esgotamento_ms,
            custo_operacional=perfil.custo_operacional,
        )

        amostra: list[Atendimento] = atend_humanos[:3] + atend_bots[:5]

        return ResultadoRodada(
            rodada=rodada,
            ataque=ataque,
            defesa=defesa,
            estoque_inicial=cfg.estoque_por_rodada,
            unidades_humanos=unidades_humanos,
            unidades_bots=unidades_bots,
            humanos_participantes=cfg.humanos_por_rodada,
            humanos_bloqueados=humanos_bloqueados,
            humanos_desistentes=humanos_desistentes,
            obs_atacante=obs_atacante,
            obs_defensor=obs_defensor,
            amostra_atendimentos=amostra,
        )
