"""Parâmetros da simulação.

Todos os números econômicos ficam aqui, para que os módulos (ambiente e agentes)
usem a mesma fonte e para que os experimentos possam variá-los pela CLI.
Os valores são ilustrativos (ordem de grandeza plausível), não medições reais.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .contratos import ModoDefesa, TaticaAtaque


@dataclass(frozen=True)
class CustoTatica:
    """Custo do Scalper para executar uma tática em uma rodada."""

    fixo: float
    """Infraestrutura base da rodada (VPS, pacote de proxies, licença de ferramenta...)."""
    por_unidade: float
    """Custo por unidade de intensidade (requisição, proxy+conta, navegador+solver, identidade)."""
    intensidade_padrao: int
    """Intensidade usada quando o agente não especifica uma."""
    intensidade_maxima: int

    def custo(self, intensidade: int) -> float:
        if intensidade <= 0:
            return 0.0
        return self.fixo + self.por_unidade * intensidade


@dataclass(frozen=True)
class PerfilDefesa:
    """Custos e efeitos colaterais de um modo de defesa."""

    custo_operacional: float
    """Custo de infraestrutura/serviços por rodada (WAF, fila, SMS de 2FA...)."""
    prob_desistencia_humano: float
    """Probabilidade de um cliente legítimo desistir pelo atrito do modo."""
    parametro_padrao: int
    """Parâmetro padrão (ex.: requisições por IP no rate limit). 0 = não se aplica."""


def _custos_padrao() -> dict[TaticaAtaque, CustoTatica]:
    return {
        TaticaAtaque.FLOOD_IP_UNICO: CustoTatica(fixo=50, por_unidade=0.05, intensidade_padrao=2000, intensidade_maxima=10000),
        TaticaAtaque.PROXIES_DISTRIBUIDOS: CustoTatica(fixo=300, por_unidade=4.0, intensidade_padrao=300, intensidade_maxima=2000),
        TaticaAtaque.NAVEGADOR_HEADLESS: CustoTatica(fixo=800, por_unidade=18.0, intensidade_padrao=150, intensidade_maxima=600),
        TaticaAtaque.IDENTIDADES_REAIS: CustoTatica(fixo=500, por_unidade=150.0, intensidade_padrao=60, intensidade_maxima=200),
        TaticaAtaque.DESISTIR: CustoTatica(fixo=0, por_unidade=0, intensidade_padrao=0, intensidade_maxima=0),
    }


def _perfis_padrao() -> dict[ModoDefesa, PerfilDefesa]:
    return {
        ModoDefesa.FIFO: PerfilDefesa(custo_operacional=0, prob_desistencia_humano=0.00, parametro_padrao=0),
        ModoDefesa.RATE_LIMIT_IP: PerfilDefesa(custo_operacional=500, prob_desistencia_humano=0.01, parametro_padrao=5),
        ModoDefesa.FILA_POW_TOKEN: PerfilDefesa(custo_operacional=3000, prob_desistencia_humano=0.08, parametro_padrao=3),
        ModoDefesa.SORTEIO_IDENTIDADE: PerfilDefesa(custo_operacional=6000, prob_desistencia_humano=0.15, parametro_padrao=0),
    }


@dataclass
class ConfigSimulacao:
    seed: int = 42
    rodadas: int = 5

    # Evento
    estoque_por_rodada: int = 100
    humanos_por_rodada: int = 300
    preco_promocional: float = 500.0
    preco_revenda: float = 1200.0

    # Scalper
    orcamento_scalper_por_rodada: float = 15000.0
    custos_tatica: dict[TaticaAtaque, CustoTatica] = field(default_factory=_custos_padrao)

    # Plataforma
    perfis_defesa: dict[ModoDefesa, PerfilDefesa] = field(default_factory=_perfis_padrao)
    modo_inicial: ModoDefesa = ModoDefesa.FIFO
    peso_atrito: float = 1.0
    """λ do objetivo da plataforma: justiça − λ·atrito − custo normalizado."""

    @property
    def margem_por_unidade(self) -> float:
        """Lucro bruto de revenda por unidade capturada pelo Scalper."""
        return self.preco_revenda - self.preco_promocional

    def custo_tatica(self, tatica: TaticaAtaque, intensidade: int) -> float:
        return self.custos_tatica[tatica].custo(intensidade)
