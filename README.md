<div align="center">

# Engenharia de Software Adversarial
### Flash Sale × Scalper Bots

<p align="center">
  <b>UNIPAMPA — Engenharia de Software Adversarial</b><br>
  <i>Da modelagem de um sistema adversarial (T1) à sua implementação com agentes (T2)</i>
</p>

</div>

---

O grupo estudou uma única interação adversarial nos dois trabalhos: a disputa pelo checkout de uma *flash sale* com estoque limitado. De um lado, o **operador de Scalper Bots** quer comprar o máximo de unidades para revender com ágio. Do outro, a **Plataforma de e-commerce** quer distribuir o estoque a clientes legítimos com o mínimo de atrito.

| | Trabalho 1 — Análise | Trabalho 2 — Implementação |
| :--- | :--- | :--- |
| **O que é** | Modelo estático (jogo 2x2), modelo dinâmico em 3 rodadas, ameaças e riscos, arquitetura planejada | Protótipo multiagente em Python: Scalper × Plataforma em rodadas adaptativas, com agentes híbridos (regras explícitas + Agno/Groq) |
| **Documento** | [`trabalho1/README.md`](trabalho1/README.md) | [`trabalho2/README.md`](trabalho2/README.md) |
| **Vídeo** | [YouTube](https://www.youtube.com/watch?v=ChZ1d21_zDU) | [YouTube](https://www.youtube.com/watch?v=e4fkzkbcbrU) (9:21) |
| **Slides** | [PDF](https://drive.google.com/file/d/1EjfK8Uhjp4YEU_AqnSblfvfQnJEQJuIi/view?usp=sharing) · [Reveal.js (branch `slides`)](https://github.com/rodrigothoma/trabalho-adversarial/tree/slides) | [`trabalho2/slides/`](trabalho2/slides/) (Reveal.js com o *replay* da simulação) |
| **Enunciado** | [`trabalho1/fontes/enunciado.md`](trabalho1/fontes/enunciado.md) | [`trabalho2/fontes/enunciado.md`](trabalho2/fontes/enunciado.md) |

## Integrantes

| Integrante | Trabalho 1 | Trabalho 2 |
| :--- | :--- | :--- |
| **Fade Hassan Husein Kanaan** | Modelo estático (2x2) e arquitetura para o T2 | Núcleo, integração Agno/LLM, guardrails, evidências e análise consolidada |
| **Rodrigo Thoma da Silva** | Proposta, sistema e pressupostos | Ambiente: checkout simulado, população e defesas |
| **Artur Wahlbrink Kraemer** | Modelo dinâmico e pergunta final | Agente Scalper |
| **Gabriel Camargo Ortiz** | Superfície de ataque, ameaças e riscos | Agente Plataforma, limitações e melhorias |

## Executar o Trabalho 2

Requisito: [uv](https://docs.astral.sh/uv/).

```bash
cd trabalho2
uv sync
uv run python -m flashsale --rodadas 12 --seed 42   # execução canônica
uv run python -m flashsale --rodadas 12 --experimentos  # contrafactuais
uv run pytest -q
```

Os detalhes, incluindo o modo com LLM (`--modo llm`), estão na [seção 3 do README do T2](trabalho2/README.md#3-como-executar).

## Estrutura do repositório

```
.
├── trabalho1/            # análise: README, diagramas (PlantUML) e fontes
│   ├── diagramas/
│   └── fontes/
└── trabalho2/            # implementação: código, testes, evidências e slides
    ├── flashsale/        # pacote Python (núcleo, ambiente e agentes)
    ├── tests/
    ├── resultados/exemplo/  # execuções de referência commitadas
    ├── slides/
    └── fontes/
```
