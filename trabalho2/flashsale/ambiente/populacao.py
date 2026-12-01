"""Geração do tráfego da rodada: clientes legítimos e bots conforme a tática."""

from __future__ import annotations

import random

from ..contratos import Requisicao, TaticaAtaque


def _ip_residencial(indice: int, rodada: int) -> str:
    return f"177.{(indice // 250) % 250}.{indice % 250}.{(rodada % 250) + 1}"


def gerar_humanos(
    n: int,
    rodada: int,
    rng: random.Random,
    id_inicial: int = 0,
) -> list[Requisicao]:
    """Gera requisições de clientes legítimos para a rodada."""
    reqs: list[Requisicao] = []
    # ~10% dos clientes móveis compartilham poucos IPs de operadora (CGNAT)
    pool_cgnat = [f"189.40.{rodada % 200}.{j}" for j in range(1, 5)]

    for i in range(n):
        em_cgnat = rng.random() < 0.10
        ip = rng.choice(pool_cgnat) if em_cgnat else _ip_residencial(i, rodada)
        rede = "movel" if em_cgnat else "residencial"
        conta_nova = rng.random() < 0.10
        idade = rng.randint(1, 6) if conta_nova else rng.randint(30, 2000)

        reqs.append(
            Requisicao(
                id=id_inicial + i,
                conta=f"h{rodada}-{i}",
                cpf=f"cpf-h{rodada}-{i}",
                ip=ip,
                rede=rede,
                chegada_ms=rng.uniform(2000, 5000),
                executa_js=True,
                prob_resolver_desafio=0.90,
                idade_conta_dias=idade,
                tem_2fa=rng.random() < 0.95,
                eh_bot=False,
            )
        )
    return reqs


def gerar_bots(
    tatica: TaticaAtaque,
    intensidade: int,
    rodada: int,
    rng: random.Random,
    id_inicial: int = 0,
) -> list[Requisicao]:
    """Gera requisições automatizadas de acordo com a tática do Scalper."""
    if tatica == TaticaAtaque.DESISTIR or intensidade <= 0:
        return []

    reqs: list[Requisicao] = []
    for i in range(intensidade):
        req_id = id_inicial + i

        if tatica == TaticaAtaque.FLOOD_IP_UNICO:
            idx_conta = i % 20
            reqs.append(
                Requisicao(
                    id=req_id,
                    conta=f"b-flood-{rodada}-{idx_conta}",
                    cpf=f"cpf-b-flood-{rodada}-{idx_conta}",
                    ip="45.10.0.1",
                    rede="datacenter",
                    chegada_ms=rng.uniform(5, 300),
                    executa_js=False,
                    prob_resolver_desafio=0.0,
                    idade_conta_dias=0,
                    tem_2fa=False,
                    eh_bot=True,
                )
            )
        elif tatica == TaticaAtaque.PROXIES_DISTRIBUIDOS:
            reqs.append(
                Requisicao(
                    id=req_id,
                    conta=f"b-prox-{rodada}-{i}",
                    cpf=f"cpf-b-prox-{rodada}-{i}",
                    ip=f"179.{(i // 250) % 250}.{i % 250}.{(rodada % 250) + 1}",
                    rede="residencial",
                    chegada_ms=rng.uniform(10, 500),
                    executa_js=False,
                    prob_resolver_desafio=0.0,
                    idade_conta_dias=rng.randint(0, 3),
                    tem_2fa=False,
                    eh_bot=True,
                )
            )
        elif tatica == TaticaAtaque.NAVEGADOR_HEADLESS:
            reqs.append(
                Requisicao(
                    id=req_id,
                    conta=f"b-head-{rodada}-{i}",
                    cpf=f"cpf-b-head-{rodada}-{i}",
                    ip=f"186.{(i // 250) % 250}.{i % 250}.{(rodada % 250) + 1}",
                    rede="residencial",
                    chegada_ms=rng.uniform(300, 1500),
                    executa_js=True,
                    prob_resolver_desafio=0.85,
                    idade_conta_dias=rng.randint(0, 5),
                    tem_2fa=False,
                    eh_bot=True,
                )
            )
        elif tatica == TaticaAtaque.IDENTIDADES_REAIS:
            em_movel = rng.random() < 0.20
            ip = (
                f"191.{(i // 250) % 250}.{i % 250}.{(rodada % 250) + 1}"
                if em_movel
                else f"200.{(i // 250) % 250}.{i % 250}.{(rodada % 250) + 1}"
            )
            reqs.append(
                Requisicao(
                    id=req_id,
                    conta=f"b-id-{rodada}-{i}",
                    cpf=f"cpf-b-id-{rodada}-{i}",
                    ip=ip,
                    rede="movel" if em_movel else "residencial",
                    chegada_ms=rng.uniform(1500, 4000),
                    executa_js=True,
                    prob_resolver_desafio=0.90,
                    idade_conta_dias=rng.randint(100, 1500),
                    tem_2fa=True,
                    eh_bot=True,
                )
            )

    return reqs
