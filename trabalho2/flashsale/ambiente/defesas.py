"""Pipeline de defesas comutáveis (DEFENSE_MODE 0–3 do T1)."""

from __future__ import annotations

import random
from collections import Counter
from dataclasses import dataclass

from ..contratos import Atendimento, ModoDefesa, Requisicao, RespostaHTTP


@dataclass
class ResultadoDefesa:
    """Saída do pipeline de defesa antes da agregação de observações."""

    atendimentos: list[Atendimento]
    tempo_esgotamento_ms: float | None
    avisos_publicos: list[str]
    taxa_sucesso_desafio: float | None = None


def aplicar_fifo(reqs: list[Requisicao], estoque: int) -> ResultadoDefesa:
    """Modo 0: atende por ordem de chegada até zerar o estoque."""
    ordenadas = sorted(reqs, key=lambda r: r.chegada_ms)
    restante = estoque
    esgotou_em: float | None = None
    atendimentos: list[Atendimento] = []

    for r in ordenadas:
        if restante > 0:
            restante -= 1
            resp = RespostaHTTP(200, "pedido confirmado")
            if restante == 0:
                esgotou_em = r.chegada_ms
        else:
            resp = RespostaHTTP(409, "estoque esgotado")
        atendimentos.append(Atendimento(r, resp))

    return ResultadoDefesa(
        atendimentos=atendimentos,
        tempo_esgotamento_ms=esgotou_em,
        avisos_publicos=[],
    )


def aplicar_rate_limit_ip(
    reqs: list[Requisicao],
    estoque: int,
    limite_por_ip: int,
) -> ResultadoDefesa:
    """Modo 1: limita requisições por IP em ordem de chegada (HTTP 429)."""
    ordenadas = sorted(reqs, key=lambda r: r.chegada_ms)
    contagem_ip: Counter[str] = Counter()
    restante = estoque
    esgotou_em: float | None = None
    atendimentos: list[Atendimento] = []

    for r in ordenadas:
        contagem_ip[r.ip] += 1
        if contagem_ip[r.ip] > limite_por_ip:
            resp = RespostaHTTP(
                429,
                "limite de requisicoes por IP excedido",
                headers={"Retry-After": "10"},
            )
        elif restante > 0:
            restante -= 1
            resp = RespostaHTTP(200, "pedido confirmado")
            if restante == 0:
                esgotou_em = r.chegada_ms
        else:
            resp = RespostaHTTP(409, "estoque esgotado")
        atendimentos.append(Atendimento(r, resp))

    return ResultadoDefesa(
        atendimentos=atendimentos,
        tempo_esgotamento_ms=esgotou_em,
        avisos_publicos=[],
    )


def aplicar_fila_pow_token(
    reqs: list[Requisicao],
    estoque: int,
    rng: random.Random,
) -> ResultadoDefesa:
    """Modo 2: sala de espera com PoW e posição aleatória na fila."""
    atendimentos: list[Atendimento] = []
    habilitados: list[tuple[float, Requisicao]] = []
    resolvidos = 0

    for r in reqs:
        if not r.executa_js:
            atendimentos.append(
                Atendimento(
                    r,
                    RespostaHTTP(
                        302,
                        "redirecionado para sala de espera",
                        headers={"Location": "/fila"},
                    ),
                )
            )
            continue

        if rng.random() < r.prob_resolver_desafio:
            resolvidos += 1
            habilitados.append((rng.random(), r))
        else:
            atendimentos.append(
                Atendimento(r, RespostaHTTP(403, "falha no desafio PoW"))
            )

    habilitados.sort(key=lambda item: item[0])
    restante = estoque

    for _, r in habilitados:
        if restante > 0:
            restante -= 1
            resp = RespostaHTTP(200, "pedido confirmado na fila")
        else:
            resp = RespostaHTTP(409, "estoque esgotado")
        atendimentos.append(Atendimento(r, resp))

    taxa_desafio = resolvidos / len(reqs) if reqs else 0.0
    return ResultadoDefesa(
        atendimentos=atendimentos,
        # A posição na fila é sorteada e não depende de chegada_ms, então a
        # chegada do último comprador não diz quando o estoque acabou.
        tempo_esgotamento_ms=None,
        avisos_publicos=["sala de espera ativa com verificacao PoW"],
        taxa_sucesso_desafio=taxa_desafio,
    )


def aplicar_sorteio_identidade(
    reqs: list[Requisicao],
    estoque: int,
    rng: random.Random,
) -> ResultadoDefesa:
    """Modo 3: inscrição 1/CPF + 2FA obrigatório + sorteio ponderado por histórico."""
    atendimentos: list[Atendimento] = []
    cpfs_vistos: set[str] = set()
    elegiveis: list[tuple[float, Requisicao]] = []

    for r in sorted(reqs, key=lambda req: req.chegada_ms):
        if r.cpf in cpfs_vistos:
            atendimentos.append(
                Atendimento(r, RespostaHTTP(403, "CPF ja inscrito na janela"))
            )
            continue
        cpfs_vistos.add(r.cpf)

        if not r.tem_2fa:
            atendimentos.append(
                Atendimento(r, RespostaHTTP(401, "autenticacao 2FA obrigatoria"))
            )
            continue

        peso = 0.2 if r.idade_conta_dias < 7 else 1.0
        chave_sorteio = rng.random() ** (1.0 / peso)
        elegiveis.append((chave_sorteio, r))

    elegiveis.sort(key=lambda item: item[0], reverse=True)

    for idx, (_, r) in enumerate(elegiveis):
        if idx < estoque:
            resp = RespostaHTTP(200, "contemplado no sorteio")
        else:
            resp = RespostaHTTP(202, "inscrito no sorteio, nao contemplado")
        atendimentos.append(Atendimento(r, resp))

    return ResultadoDefesa(
        atendimentos=atendimentos,
        # Não há corrida no sorteio: o resultado sai depois que a janela de
        # inscrição fecha, então não existe "tempo até esgotar".
        tempo_esgotamento_ms=None,
        avisos_publicos=[
            "venda por sorteio entre inscritos",
            "2FA obrigatorio",
            "limite de 1 unidade por CPF",
        ],
    )


def executar_pipeline_defesa(
    modo: ModoDefesa,
    reqs: list[Requisicao],
    estoque: int,
    parametro: int,
    rng: random.Random,
) -> ResultadoDefesa:
    """Despacha o tráfego para o modo de defesa selecionado."""
    if modo == ModoDefesa.FIFO:
        return aplicar_fifo(reqs, estoque)
    if modo == ModoDefesa.RATE_LIMIT_IP:
        return aplicar_rate_limit_ip(reqs, estoque, limite_por_ip=parametro)
    if modo == ModoDefesa.FILA_POW_TOKEN:
        return aplicar_fila_pow_token(reqs, estoque, rng)
    return aplicar_sorteio_identidade(reqs, estoque, rng)
