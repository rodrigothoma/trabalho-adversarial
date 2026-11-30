"""Loop de rodadas adversariais: ação -> resposta -> observação -> adaptação.

Em cada rodada ``r``:
    1. AÇÃO        — Scalper e Plataforma já decidiram (no fim da rodada r-1)
                     a tática e o modo de defesa; as escolhas são simultâneas,
                     como no jogo 2x2 do T1, e nenhum lado vê a escolha do outro.
    2. RESPOSTA    — o ambiente executa o checkout com essas escolhas.
    3. OBSERVAÇÃO  — cada lado recebe SOMENTE a sua observação parcial.
    4. ADAPTAÇÃO   — cada lado decide a rodada r+1 a partir do que observou
                     (regras explícitas ou LLM validado pelas regras).

A decisão tomada depois da última rodada também é registrada (não executada),
para que a tabela do relatório mostre a adaptação final.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Literal

from .config import ConfigSimulacao
from .contratos import (
    AgentePlataforma,
    AgenteScalper,
    Ambiente,
    DecisaoAtaque,
    DecisaoDefesa,
    ModoDefesa,
    PropostaAtaque,
    PropostaDefesa,
    ResultadoRodada,
    TaticaAtaque,
)
from .evidencias import RegistroEvidencias, serializar

ModoDecisao = Literal["regras", "llm"]


@dataclass
class OpcoesExecucao:
    modo: ModoDecisao = "regras"
    defensor_estatico: ModoDefesa | None = None
    """Contrafactual: a Plataforma não adapta e usa sempre este modo."""
    atacante_estatico: TaticaAtaque | None = None
    """Contrafactual: o Scalper não adapta e usa sempre esta tática."""


class Orquestrador:
    def __init__(
        self,
        config: ConfigSimulacao,
        ambiente: Ambiente,
        scalper: AgenteScalper,
        plataforma: AgentePlataforma,
        registro: RegistroEvidencias,
        opcoes: OpcoesExecucao | None = None,
    ):
        self.config = config
        self.ambiente = ambiente
        self.scalper = scalper
        self.plataforma = plataforma
        self.registro = registro
        self.opcoes = opcoes or OpcoesExecucao()
        self.historico_scalper: list[dict[str, Any]] = []
        self.historico_plataforma: list[dict[str, Any]] = []
        self.resultados: list[ResultadoRodada] = []

        self._llm_scalper = None
        self._llm_plataforma = None
        if self.opcoes.modo == "llm":
            from .llm import DecisorLLM

            if self.opcoes.atacante_estatico is None:
                self._llm_scalper = DecisorLLM(scalper, PropostaAtaque, "atacante")
            if self.opcoes.defensor_estatico is None:
                self._llm_plataforma = DecisorLLM(plataforma, PropostaDefesa, "defensor")

    # ------------------------------------------------------------------
    # Decisões
    # ------------------------------------------------------------------

    def _decidir_ataque(self, rodada: int) -> DecisaoAtaque:
        if self.opcoes.atacante_estatico is not None:
            tatica = self.opcoes.atacante_estatico
            return DecisaoAtaque(
                acao=tatica,
                intensidade=self.config.custos_tatica[tatica].intensidade_padrao,
                justificativa="Agente estático (contrafactual): não adapta.",
                hipotese_sobre_adversario="—",
                fonte="estatica",
            )

        regras = self.scalper.decidir_por_regras()
        if self._llm_scalper is None:
            return regras

        self.registro.registrar(rodada, "recomendacao_regras", "scalper", regras)
        resp = self._llm_scalper.propor(rodada, self.historico_scalper)
        self.registro.registrar(rodada, "proposta_llm", "scalper", {
            "proposta": resp.proposta, "erro": resp.erro, "ferramentas_chamadas": resp.ferramentas_chamadas,
            "bloqueio_guardrail": resp.bloqueio_guardrail, "proposta_bloqueada": resp.proposta_bloqueada,
        })
        if resp.proposta is None:
            return regras.model_copy(update={"fonte": "llm->fallback", "observacao_validacao": resp.erro or ""})
        # Defesa em profundidade: o post_hook do Agno já aplica validar(); repetimos aqui
        # para o caso de o LLM ser trocado por outro decisor sem guardrails.
        ok, motivo = self.scalper.validar(resp.proposta)
        if not ok:
            return regras.model_copy(update={"fonte": "llm->fallback", "observacao_validacao": f"proposta do LLM rejeitada: {motivo}"})
        return DecisaoAtaque(**resp.proposta.model_dump(), fonte="llm")

    def _decidir_defesa(self, rodada: int) -> DecisaoDefesa:
        if self.opcoes.defensor_estatico is not None:
            modo = self.opcoes.defensor_estatico
            return DecisaoDefesa(
                acao=modo,
                parametro=self.config.perfis_defesa[modo].parametro_padrao,
                justificativa="Agente estático (contrafactual): não adapta.",
                hipotese_sobre_adversario="—",
                fonte="estatica",
            )

        regras = self.plataforma.decidir_por_regras()
        if self._llm_plataforma is None:
            return regras

        self.registro.registrar(rodada, "recomendacao_regras", "plataforma", regras)
        resp = self._llm_plataforma.propor(rodada, self.historico_plataforma)
        self.registro.registrar(rodada, "proposta_llm", "plataforma", {
            "proposta": resp.proposta, "erro": resp.erro, "ferramentas_chamadas": resp.ferramentas_chamadas,
            "bloqueio_guardrail": resp.bloqueio_guardrail, "proposta_bloqueada": resp.proposta_bloqueada,
        })
        if resp.proposta is None:
            return regras.model_copy(update={"fonte": "llm->fallback", "observacao_validacao": resp.erro or ""})
        ok, motivo = self.plataforma.validar(resp.proposta)
        if not ok:
            return regras.model_copy(update={"fonte": "llm->fallback", "observacao_validacao": f"proposta do LLM rejeitada: {motivo}"})
        return DecisaoDefesa(**resp.proposta.model_dump(), fonte="llm")

    # ------------------------------------------------------------------
    # Loop principal
    # ------------------------------------------------------------------

    def executar(self) -> list[ResultadoRodada]:
        n = self.config.rodadas
        if n < 3:
            raise ValueError("O enunciado exige pelo menos 3 rodadas conectadas.")

        ataque = self._decidir_ataque(1)
        defesa = self._decidir_defesa(1)

        for r in range(1, n + 1):
            # 1. AÇÃO
            self.registro.registrar(r, "acao", "scalper", ataque)
            self.registro.registrar(r, "acao", "plataforma", defesa)
            self.registro.mostrar_decisoes(r, ataque, defesa)

            # 2. RESPOSTA
            resultado = self.ambiente.executar_rodada(r, ataque, defesa)
            self._checar_invariantes(resultado)
            self.resultados.append(resultado)
            self.registro.registrar(r, "resposta", "ambiente", {
                "unidades_humanos": resultado.unidades_humanos,
                "unidades_bots": resultado.unidades_bots,
                "indice_justica": resultado.indice_justica,
                "humanos_bloqueados": resultado.humanos_bloqueados,
                "humanos_desistentes": resultado.humanos_desistentes,
                "atrito": resultado.atrito,
                "lucro_scalper": resultado.lucro_scalper,
                "custo_plataforma": resultado.custo_plataforma,
                "amostra_atendimentos": resultado.amostra_atendimentos,
            })

            # 3. OBSERVAÇÃO (parcial, cada lado vê só a sua)
            self.scalper.observar(resultado.obs_atacante)
            self.plataforma.observar(resultado.obs_defensor)
            self.registro.registrar(r, "observacao", "scalper", resultado.obs_atacante)
            self.registro.registrar(r, "observacao", "plataforma", resultado.obs_defensor)
            self.registro.mostrar_resultado(resultado)
            self.historico_scalper.append({
                "rodada": r,
                "sua_decisao": {"acao": ataque.acao.value, "intensidade": ataque.intensidade, "justificativa": ataque.justificativa},
                "observado": serializar(resultado.obs_atacante),
            })
            self.historico_plataforma.append({
                "rodada": r,
                "sua_decisao": {"acao": defesa.acao.value, "parametro": defesa.parametro, "justificativa": defesa.justificativa},
                "observado": serializar(resultado.obs_defensor),
            })

            # 4. ADAPTAÇÃO (decisão para a próxima rodada)
            prox_ataque = self._decidir_ataque(r + 1)
            prox_defesa = self._decidir_defesa(r + 1)
            self.registro.registrar(r, "adaptacao", "scalper", {
                "proxima_decisao": prox_ataque, "mudou": prox_ataque.acao != ataque.acao,
                "executada": r < n,
            })
            self.registro.registrar(r, "adaptacao", "plataforma", {
                "proxima_decisao": prox_defesa, "mudou": prox_defesa.acao != defesa.acao,
                "executada": r < n,
            })
            self._mostrar_adaptacao(r, ataque, prox_ataque, defesa, prox_defesa)
            ataque, defesa = prox_ataque, prox_defesa

        return self.resultados

    def _mostrar_adaptacao(self, r: int, a0: DecisaoAtaque, a1: DecisaoAtaque, d0: DecisaoDefesa, d1: DecisaoDefesa) -> None:
        def seta(antes: str, depois: str) -> str:
            return f"{antes} → [bold]{depois}[/bold]" if antes != depois else f"{antes} (mantém)"

        self.registro.mostrar_texto(
            f"Adaptação após a rodada {r}: Scalper {seta(a0.acao.value, a1.acao.value)} | "
            f"Plataforma {seta(d0.acao.value, d1.acao.value)}\n",
            estilo="yellow",
        )

    def _checar_invariantes(self, r: ResultadoRodada) -> None:
        if r.vendidas > r.estoque_inicial:
            raise AssertionError(f"Overselling na rodada {r.rodada}: {r.vendidas} > {r.estoque_inicial}")
        if r.obs_atacante.unidades_obtidas != r.unidades_bots:
            raise AssertionError("Observação do Scalper diverge das unidades obtidas pelos bots.")
