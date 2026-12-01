"""Política adaptativa da Plataforma com telemetria agregada do checkout."""

from __future__ import annotations

from dataclasses import asdict
from typing import Any, Callable

from ..config import ConfigSimulacao
from ..contratos import DecisaoDefesa, ModoDefesa, ObservacaoDefensor, PropostaDefesa

_MODOS = tuple(ModoDefesa)
_LIMIAR_VENDAS_SUSPEITAS = 0.35
_LIMIAR_INTERVENCOES = 0.15
_LIMIAR_CONCENTRACAO = 0.10
_LIMIAR_DATACENTER = 0.20
_LIMIAR_CONTAS_NOVAS = 0.25
_LIMIAR_SUCESSO_DESAFIO = 0.50
_OBSERVACOES_PARA_REDUZIR = 2

_PESOS = {
    "concentracao_top_ip": 0.15,
    "fracao_datacenter": 0.15,
    "fracao_contas_novas": 0.15,
    "compartilhamento_ip": 0.10,
    "fracao_vendas_suspeitas": 0.30,
    "fracao_intervencoes": 0.15,
}

_STATUS_POR_MODO = {
    ModoDefesa.FIFO: {},
    ModoDefesa.RATE_LIMIT_IP: {429: "limite por IP"},
    ModoDefesa.FILA_POW_TOKEN: {302: "redirecionamento à fila", 403: "falha de desafio/token"},
    ModoDefesa.SORTEIO_IDENTIDADE: {401: "falha de 2FA", 403: "inscrição duplicada"},
}


def _fracao(valor: float) -> float:
    return min(1.0, max(0.0, valor))


class AgentePlataformaAdaptativa:
    nome = "Plataforma"

    def __init__(self, config: ConfigSimulacao):
        self._config = config
        self._observacao: ObservacaoDefensor | None = None
        self._observacoes_normais = 0

    def observar(self, obs: ObservacaoDefensor) -> None:
        if self._observacao is None or self._observacao.modo_aplicado != obs.modo_aplicado:
            self._observacoes_normais = 0
        self._observacao = obs
        estado = self.avaliar_ameaca()["estado"]
        if estado == "sem ameaça":
            self._observacoes_normais += 1
        else:
            self._observacoes_normais = 0

    def avaliar_ameaca(self) -> dict[str, Any]:
        """Retorna o escore agregado, o subtotal do tráfego, os sinais HTTP e a recomendação."""
        obs = self._observacao
        if obs is None:
            return {
                "escore": 0.0,
                "escore_trafego": 0.0,
                "componentes": dict.fromkeys(_PESOS, 0.0),
                "respostas_relevantes": {},
                "estado": "sem observação",
                "recomendacao": ModoDefesa.FIFO.value,
                "motivo": "Começar com checkout direto, de menor atrito e custo.",
                "hipotese": "Ainda não há telemetria para inferir um padrão de tráfego.",
            }

        modo = obs.modo_aplicado
        respostas = {
            status: {"quantidade": obs.respostas_por_status.get(status, 0), "significado": significado}
            for status, significado in _STATUS_POR_MODO[modo].items()
        }
        intervencoes = sum(dados["quantidade"] for dados in respostas.values())
        componentes = {
            "concentracao_top_ip": _fracao(obs.concentracao_top_ip),
            "fracao_datacenter": _fracao(obs.fracao_datacenter),
            "fracao_contas_novas": _fracao(obs.fracao_contas_novas),
            "compartilhamento_ip": _fracao((obs.contas_por_ip_max - 1) / 9),
            "fracao_vendas_suspeitas": _fracao(obs.fracao_vendas_suspeitas) if obs.vendas else 0.0,
            "fracao_intervencoes": _fracao(intervencoes / (obs.total_requisicoes or 1)),
        }
        escore_trafego = sum(
            componentes[sinal] * _PESOS[sinal]
            for sinal in ("concentracao_top_ip", "fracao_datacenter", "fracao_contas_novas", "compartilhamento_ip")
        )
        suspeitas = componentes["fracao_vendas_suspeitas"]
        recomendado = modo
        if suspeitas >= _LIMIAR_VENDAS_SUSPEITAS:
            estado = "ameaça ativa"
            recomendado, hipotese = self._escalar(obs)
            motivo = (
                "Aumentar a proteção para recuperar justiça nas vendas, com maior atrito e custo."
                if recomendado != modo
                else "Manter o nível máximo disponível diante das vendas suspeitas persistentes."
            )
        elif componentes["fracao_intervencoes"] >= _LIMIAR_INTERVENCOES:
            estado = "ameaça contida"
            hipotese = "Há muitas intervenções da defesa e poucas vendas suspeitas observadas."
            motivo = "Manter a defesa diante das intervenções observadas e evitar o atrito e o custo de escalar."
        else:
            estado = "sem ameaça"
            hipotese = "As vendas suspeitas e as intervenções ficaram abaixo dos limiares de ameaça."
            if self._observacoes_normais >= _OBSERVACOES_PARA_REDUZIR and modo.nivel > 0:
                recomendado = _MODOS[modo.nivel - 1]
                motivo = "Reduzir um nível após duas observações normais para poupar atrito e custo."
            elif modo == ModoDefesa.FIFO:
                motivo = "Manter o checkout direto para minimizar atrito e custo."
            else:
                motivo = "Aguardar a segunda observação normal antes de reduzir a proteção."

        return {
            "escore": _fracao(sum(componentes[sinal] * peso for sinal, peso in _PESOS.items())),
            "escore_trafego": escore_trafego,
            "componentes": componentes,
            "respostas_relevantes": respostas,
            "estado": estado,
            "recomendacao": recomendado.value,
            "motivo": motivo,
            "hipotese": hipotese,
        }

    def _escalar(self, obs: ObservacaoDefensor) -> tuple[ModoDefesa, str]:
        modo = obs.modo_aplicado
        proximo = _MODOS[min(modo.nivel + 1, len(_MODOS) - 1)]
        if modo == ModoDefesa.FILA_POW_TOKEN and (
            obs.taxa_sucesso_desafio is not None
            and obs.taxa_sucesso_desafio >= _LIMIAR_SUCESSO_DESAFIO
        ):
            return proximo, "Há indícios de tráfego suspeito passando pelo desafio."
        if obs.concentracao_top_ip >= _LIMIAR_CONCENTRACAO or obs.fracao_datacenter >= _LIMIAR_DATACENTER:
            return proximo, "A concentração por IP ou em datacenter sugere automação concentrada."
        if obs.fracao_contas_novas >= _LIMIAR_CONTAS_NOVAS:
            recomendado = _MODOS[max(proximo.nivel, ModoDefesa.FILA_POW_TOKEN.nivel)]
            return recomendado, "A presença de contas novas em tráfego disperso sugere automação distribuída."
        return proximo, "A fração de vendas suspeitas indica perda de justiça com a proteção atual."

    def decidir_por_regras(self) -> DecisaoDefesa:
        avaliacao = self.avaliar_ameaca()
        modo = ModoDefesa(avaliacao["recomendacao"])
        perfil = self._config.perfis_defesa[modo]
        obs = self._observacao
        justificativa = avaliacao["motivo"]
        if obs is not None:
            comp = avaliacao["componentes"]
            justica = 1.0 - comp["fracao_vendas_suspeitas"]
            atrito = _fracao(obs.reclamacoes / (obs.total_requisicoes or 1))
            custo_maximo = max(p.custo_operacional for p in self._config.perfis_defesa.values())
            custo = _fracao(obs.custo_operacional / (custo_maximo or 1))
            peso = self._config.peso_atrito
            utilidade = justica - peso * atrito - custo
            sinais_http = "".join(
                f" HTTP {status} ({dados['significado']}) registrou {dados['quantidade']} respostas."
                for status, dados in avaliacao["respostas_relevantes"].items()
            )
            desafio = ""
            if obs.modo_aplicado == ModoDefesa.FILA_POW_TOKEN and obs.taxa_sucesso_desafio is not None:
                desafio = f" A taxa de sucesso no desafio foi {obs.taxa_sucesso_desafio:.1%}."
            justificativa = (
                f"{avaliacao['estado'].capitalize()} sob {obs.modo_aplicado.value}, "
                f"com escore {avaliacao['escore']:.2f}, subtotal do perfil de tráfego "
                f"{avaliacao['escore_trafego']:.2f} e {comp['fracao_vendas_suspeitas']:.1%} "
                f"de vendas suspeitas em {obs.vendas} vendas. O IP mais ativo respondeu por "
                f"{obs.concentracao_top_ip:.1%} do tráfego, com até {obs.contas_por_ip_max} contas por IP. "
                f"Datacenters representaram {obs.fracao_datacenter:.1%}, contas novas "
                f"{obs.fracao_contas_novas:.1%} e intervenções {comp['fracao_intervencoes']:.1%}."
                f"{sinais_http}{desafio} A utilidade estimada foi {utilidade:.2f}, com justiça de "
                f"{justica:.1%}, atrito de {atrito:.1%} ({obs.reclamacoes} reclamações em "
                f"{obs.total_requisicoes} requisições, peso {peso:g}) e custo normalizado de "
                f"{custo:.1%} (custo observado de R$ {obs.custo_operacional:.2f}). "
                f"{justificativa} O modo recomendado tem custo configurado de "
                f"R$ {perfil.custo_operacional:.2f} e desistência prevista de "
                f"{perfil.prob_desistencia_humano:.1%}."
            )
        return DecisaoDefesa(
            acao=modo,
            parametro=perfil.parametro_padrao,
            justificativa=justificativa,
            hipotese_sobre_adversario=avaliacao["hipotese"],
        )

    def validar(self, proposta: PropostaDefesa) -> tuple[bool, str]:
        avaliacao = self.avaliar_ameaca()
        recomendado = ModoDefesa(avaliacao["recomendacao"])
        if proposta.acao != recomendado:
            return False, f"A política exige o modo {recomendado.value}. {avaliacao['motivo']}"
        if proposta.parametro not in (0, self._config.perfis_defesa[recomendado].parametro_padrao):
            return False, "Use 0 ou o parâmetro padrão configurado para o modo."
        return True, ""

    def contexto_llm(self) -> dict[str, Any]:
        obs = self._observacao
        return {
            "ultima_observacao": asdict(obs) if obs is not None else None,
            "avaliacao": self.avaliar_ameaca(),
            "observacoes_normais_consecutivas": self._observacoes_normais,
            "peso_atrito": self._config.peso_atrito,
            "perfis_defesa": {
                modo.value: asdict(perfil) for modo, perfil in self._config.perfis_defesa.items()
            },
        }

    def instrucoes_llm(self) -> list[str]:
        return [
            "Use apenas a telemetria agregada da Plataforma e consulte avaliar_ameaca.",
            "Proponha o modo recomendado pela ferramenta, com parâmetro 0 ou o padrão configurado.",
            "Interprete HTTP 403 como falha de desafio/token na fila e inscrição duplicada no sorteio.",
            "Use o escore total como resumo e cite os sinais e limiares que sustentam o estado.",
            "Estime o atrito pelas reclamações por requisição na telemetria.",
            "Justifique em português com números observados, equilibrando justiça, atrito e custo.",
            "Expresse a hipótese sobre o adversário como inferência a partir dos sinais observados.",
        ]

    def ferramentas_llm(self) -> list[Callable[..., Any]]:
        return [self.avaliar_ameaca]
