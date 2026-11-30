"""Testes de ACEITE do módulo Ambiente (Rodrigo).

Ficam pulados enquanto ``AmbienteFlashSale`` ainda for o stub. Descrevem o
comportamento mínimo que a mecânica precisa ter para que a adaptação dos agentes
surja da simulação (e não de uma tabela fixa). Os limiares são propositalmente
folgados: ajuste a mecânica, não os testes (se um limiar precisar mudar,
combine com o grupo e registre o motivo no commit).
"""

from __future__ import annotations

import pytest

from flashsale.ambiente import AmbienteFlashSale
from flashsale.contratos import ModoDefesa as M
from flashsale.contratos import TaticaAtaque as T

from .conftest import ataque, defesa, eh_stub


@pytest.fixture
def amb(config):
    a = AmbienteFlashSale(config)
    if eh_stub(a):
        pytest.skip("AmbienteFlashSale ainda é o stub (tarefa do Rodrigo)")
    return a


def rodar(amb, config, tatica, modo, intensidade=None):
    return amb.executar_rodada(1, ataque(tatica, config, intensidade), defesa(modo, config))


def test_sem_bots_os_humanos_levam_todo_o_estoque(amb, config):
    r = rodar(amb, config, T.DESISTIR, M.FIFO, 0)
    assert r.unidades_humanos == config.estoque_por_rodada


def test_fifo_deixa_o_flood_dominar(amb, config):
    r = rodar(amb, config, T.FLOOD_IP_UNICO, M.FIFO)
    assert r.unidades_bots >= 0.8 * config.estoque_por_rodada


def test_rate_limit_barra_flood_de_ip_unico_com_429(amb, config):
    r = rodar(amb, config, T.FLOOD_IP_UNICO, M.RATE_LIMIT_IP)
    assert r.obs_atacante.respostas_por_status.get(429, 0) > 0
    assert r.obs_atacante.retry_after_visto
    assert r.unidades_bots <= 0.1 * config.estoque_por_rodada


def test_rate_limit_nao_segura_proxies_distribuidos(amb, config):
    r = rodar(amb, config, T.PROXIES_DISTRIBUIDOS, M.RATE_LIMIT_IP)
    assert r.unidades_bots >= 0.5 * config.estoque_por_rodada


def test_fila_barra_scripts_sem_js(amb, config):
    r = rodar(amb, config, T.PROXIES_DISTRIBUIDOS, M.FILA_POW_TOKEN)
    st = r.obs_atacante.respostas_por_status
    assert st.get(302, 0) + st.get(403, 0) > 0
    assert r.obs_atacante.redirecionado_para_fila
    assert r.unidades_bots <= 0.1 * config.estoque_por_rodada


def test_headless_passa_pela_fila_melhor_que_proxies(amb, config):
    proxies = rodar(amb, config, T.PROXIES_DISTRIBUIDOS, M.FILA_POW_TOKEN)
    headless = rodar(amb, config, T.NAVEGADOR_HEADLESS, M.FILA_POW_TOKEN)
    assert headless.unidades_bots > proxies.unidades_bots
    assert headless.obs_defensor.taxa_sucesso_desafio is not None


def test_sorteio_neutraliza_headless_e_avisa_publicamente(amb, config):
    r = rodar(amb, config, T.NAVEGADOR_HEADLESS, M.SORTEIO_IDENTIDADE)
    assert r.unidades_bots <= 0.1 * config.estoque_por_rodada
    assert r.obs_atacante.avisos_publicos, "sorteio/2FA devem ser anunciados publicamente"


def test_identidades_reais_ainda_obtem_algo_no_sorteio(amb, config):
    """Risco residual (T1 §3.4): identidades reais furam o sorteio, mas a custo alto."""
    r = rodar(amb, config, T.IDENTIDADES_REAIS, M.SORTEIO_IDENTIDADE)
    assert 0 < r.unidades_bots < 0.5 * config.estoque_por_rodada


def test_defesas_mais_fortes_tem_mais_atrito(amb, config):
    fifo = rodar(amb, config, T.DESISTIR, M.FIFO, 0)
    sorteio = rodar(amb, config, T.DESISTIR, M.SORTEIO_IDENTIDADE, 0)
    assert sorteio.atrito > fifo.atrito
    assert sorteio.custo_plataforma > fifo.custo_plataforma


def test_telemetria_distingue_flood_de_proxies(amb, config):
    flood = rodar(amb, config, T.FLOOD_IP_UNICO, M.FIFO).obs_defensor
    prox = rodar(amb, config, T.PROXIES_DISTRIBUIDOS, M.FIFO).obs_defensor
    assert flood.concentracao_top_ip > 0.5
    assert prox.concentracao_top_ip < 0.05
    assert prox.fracao_contas_novas > 0.3
    assert flood.fracao_datacenter > prox.fracao_datacenter
