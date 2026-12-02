"""Testes da inferência de defesa do Scalper (``inferir_defesa``).

Cobrem o 403 ambíguo: na fila ele significa "falhou no PoW" e no sorteio
"CPF já inscrito". A inferência usa só sinais observáveis.
"""

from __future__ import annotations

from flashsale.agentes.scalper import inferir_defesa
from flashsale.contratos import ModoDefesa as M
from flashsale.contratos import TaticaAtaque as T

from .conftest import obs_atacante

AVISOS_SORTEIO = ["venda por sorteio entre inscritos", "2FA obrigatorio", "limite de 1 unidade por CPF"]
AVISOS_FILA = ["sala de espera ativa com verificacao PoW"]


def test_flood_contra_sorteio_com_muito_403_e_sorteio():
    # 2.000 requisições com só 20 CPFs: 1.980 duplicatas (403) e 20 sem 2FA (401).
    obs = obs_atacante(respostas_por_status={403: 1980, 401: 20}, avisos_publicos=AVISOS_SORTEIO,
                       unidades_obtidas=0, receita=0.0, tempo_esgotamento_ms=None)
    h = inferir_defesa(obs)
    assert h.modo == M.SORTEIO_IDENTIDADE
    assert "sorteio" in h.sinal


def test_flood_contra_sorteio_sem_avisos_usa_401_e_nao_o_403():
    obs = obs_atacante(respostas_por_status={403: 1980, 401: 20}, unidades_obtidas=0, receita=0.0,
                       tempo_esgotamento_ms=None)
    assert inferir_defesa(obs).modo == M.SORTEIO_IDENTIDADE


def test_respostas_da_fila_com_varios_403_sao_fila():
    obs = obs_atacante(tatica_usada=T.NAVEGADOR_HEADLESS, intensidade=300, requisicoes_enviadas=300,
                       respostas_por_status={302: 120, 403: 150, 200: 10, 409: 20}, redirecionado_para_fila=True,
                       avisos_publicos=AVISOS_FILA, unidades_obtidas=10, tempo_esgotamento_ms=None)
    assert inferir_defesa(obs).modo == M.FILA_POW_TOKEN


def test_fila_sem_avisos_usa_302_e_redirecionamento():
    obs = obs_atacante(respostas_por_status={302: 150, 403: 148, 200: 2}, redirecionado_para_fila=True,
                       tempo_esgotamento_ms=None)
    assert inferir_defesa(obs).modo == M.FILA_POW_TOKEN


def test_avisos_toleram_maiusculas_e_acentos():
    obs = obs_atacante(respostas_por_status={403: 100}, tempo_esgotamento_ms=None,
                       avisos_publicos=["VENDA POR SORTEIO ENTRE INSCRITOS", "Limite de 1 unidade por CPF"])
    assert inferir_defesa(obs).modo == M.SORTEIO_IDENTIDADE
    obs = obs_atacante(respostas_por_status={403: 100}, tempo_esgotamento_ms=None,
                       avisos_publicos=["Sala de Espera ativa com verificação PoW"])
    assert inferir_defesa(obs).modo == M.FILA_POW_TOKEN


def test_429_com_retry_after_e_rate_limit():
    obs = obs_atacante(respostas_por_status={429: 1990, 200: 2, 409: 8}, retry_after_visto=True)
    h = inferir_defesa(obs)
    assert h.modo == M.RATE_LIMIT_IP
    assert "429" in h.sinal


def test_so_200_e_409_e_fifo():
    assert inferir_defesa(obs_atacante()).modo == M.FIFO
