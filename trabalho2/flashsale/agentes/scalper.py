"""Agente Scalper (atacante) — operador de scalper bots.

RESPONSÁVEL: Artur (ver TAREFAS.md, seção "Artur — Agente Scalper").

Enquanto a implementação real não existe, ``AgenteScalperAdaptativo`` herda do
stub (sempre flood, não aprende). Substitua a classe inteira mantendo o nome e
os métodos do protocolo ``AgenteScalper`` em ``flashsale/contratos.py``.

``inferir_defesa`` já implementa a regra "sinal → hipótese" usada pelo agente:
ela olha SÓ o que o Scalper observa (status, cabeçalhos, redirecionamentos e
avisos públicos), nunca a configuração interna do servidor.
"""

from __future__ import annotations

import unicodedata
from dataclasses import dataclass

from ..contratos import ModoDefesa, ObservacaoAtacante
from .stubs import ScalperStub

# Trechos dos avisos públicos que identificam cada defesa. São comparados já
# normalizados (minúsculas, sem acentos), então "Verificação PoW" casa com "pow".
_AVISOS_FILA = ("sala de espera", "pow")
_AVISOS_SORTEIO = ("sorteio", "2fa", "por cpf")

# Fração mínima de respostas de bloqueio para o fallback por proporção.
_LIMIAR_PROPORCAO = 0.2


@dataclass(frozen=True)
class HipoteseDefesa:
    """Palpite do Scalper sobre a defesa ativa e o sinal que o sustentou."""

    modo: ModoDefesa
    sinal: str


def _normalizar(texto: str) -> str:
    """Minúsculas e sem acentos, para comparar avisos de forma tolerante."""
    sem_acento = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode("ascii")
    return sem_acento.casefold().strip()


def _avisos_casam(avisos: list[str], trechos: tuple[str, ...]) -> list[str]:
    """Devolve os avisos (originais) que contêm algum dos trechos."""
    return [a for a in avisos if any(t in _normalizar(a) for t in trechos)]


def inferir_defesa(obs: ObservacaoAtacante) -> HipoteseDefesa:
    """Infere a defesa ativa a partir do que o Scalper observou na rodada.

    O 403 é ambíguo (na fila = falhou no PoW; no sorteio = CPF já inscrito),
    então ele só é usado por último. Prioridade:
      1. avisos públicos;
      2. códigos exclusivos de um modo (302/redirecionamento → fila; 401/202 → sorteio);
      3. proporções de 429/Retry-After e de 403 como fallback.
    """
    status = obs.respostas_por_status
    total = sum(status.values()) or 1

    # 1) Avisos públicos: texto explícito do defensor, o sinal mais forte.
    fila = _avisos_casam(obs.avisos_publicos, _AVISOS_FILA)
    sorteio = _avisos_casam(obs.avisos_publicos, _AVISOS_SORTEIO)
    if sorteio and not fila:
        return HipoteseDefesa(ModoDefesa.SORTEIO_IDENTIDADE, f"avisos públicos: {'; '.join(sorteio)}")
    if fila and not sorteio:
        return HipoteseDefesa(ModoDefesa.FILA_POW_TOKEN, f"avisos públicos: {'; '.join(fila)}")

    # 2) Códigos que só um modo devolve.
    n302 = status.get(302, 0)
    n_sorteio = status.get(401, 0) + status.get(202, 0)
    tem_fila = n302 > 0 or obs.redirecionado_para_fila
    if tem_fila and not n_sorteio:
        return HipoteseDefesa(
            ModoDefesa.FILA_POW_TOKEN,
            f"{n302} respostas 302 / redirecionado à sala de espera",
        )
    if n_sorteio and not tem_fila:
        return HipoteseDefesa(
            ModoDefesa.SORTEIO_IDENTIDADE,
            f"{status.get(401, 0)} respostas 401 e {status.get(202, 0)} respostas 202 (inscrição/2FA)",
        )

    # 3) Fallback por proporção: só chega aqui sem aviso nem código exclusivo.
    n429, n403 = status.get(429, 0), status.get(403, 0)
    if obs.retry_after_visto or n429 / total >= _LIMIAR_PROPORCAO:
        return HipoteseDefesa(
            ModoDefesa.RATE_LIMIT_IP,
            f"{n429} de {total} respostas 429" + (" com Retry-After" if obs.retry_after_visto else ""),
        )
    if n403 / total >= _LIMIAR_PROPORCAO:
        # 403 sem 302/401/202 nem avisos: mais compatível com a fila (desafio PoW),
        # mas é o sinal mais fraco porque o sorteio também devolve 403.
        return HipoteseDefesa(
            ModoDefesa.FILA_POW_TOKEN,
            f"{n403} de {total} respostas 403 sem outro sinal (403 é ambíguo; hipótese fraca)",
        )

    return HipoteseDefesa(ModoDefesa.FIFO, "nenhum sinal de bloqueio (só 200/409)")


class AgenteScalperAdaptativo(ScalperStub):  # TODO(Artur): substituir pela implementação real
    nome = "Scalper"
