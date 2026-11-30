"""Pipeline de defesas comutáveis (DEFENSE_MODE 0–3 do T1).

RESPONSÁVEL: Rodrigo (ver TAREFAS.md).

Sugestão de organização (livre para mudar, desde que os testes passem):

    def aplicar_fifo(reqs, estoque, ...) -> list[Atendimento]
    def aplicar_rate_limit_ip(reqs, estoque, limite_por_ip, ...) -> list[Atendimento]
    def aplicar_fila_pow_token(reqs, estoque, dificuldade, rng, ...) -> list[Atendimento]
    def aplicar_sorteio_identidade(reqs, estoque, rng, ...) -> list[Atendimento]
"""
