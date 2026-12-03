# Slides do Trabalho 2

Apresentação em Reveal.js com a mesma identidade visual do T1 (`styles.css`, da branch `slides`), mais os componentes do T2 (`t2.css` e `app.js`).

## Como abrir

Abra `index.html` no navegador. O Reveal.js e as fontes vêm de CDN, então é preciso estar conectado à internet.

Se o navegador bloquear arquivos locais, sirva a pasta:

```bash
cd trabalho2/slides
python3 -m http.server 8000      # abrir http://localhost:8000
```

| Tecla | Ação |
| :--- | :--- |
| `→` / `←` | próximo / slide anterior |
| `S` | janela do apresentador, com o roteiro de fala de cada slide (notas) |
| `F` | tela cheia |
| `Esc` | visão geral dos slides |

## Dados

Nenhum número dos slides foi digitado à mão. O `dados.js` é gerado a partir das execuções commitadas em `../resultados/exemplo/`:

```bash
cd trabalho2
uv run python slides/gerar_dados.py
```

Ele inclui:

- as 12 rodadas da execução canônica (replay do slide 7);
- a matriz tática × defesa, medida rodando o ambiente em 30 seeds (slide 4);
- os contrafactuais (slide 8);
- as propostas do LLM × regras da execução com Groq (slide 9).

## Roteiro do vídeo (até 10 min)

| Slide | Conteúdo | Quem | Tempo |
| :---: | :--- | :--- | :---: |
| 1 | Capa | Rodrigo | 0:20 |
| 2 | Escopo: do T1 ao T2, requisitos | Rodrigo | 0:50 |
| 3 | Arquitetura e ciclo da rodada | Fade | 1:00 |
| 4 | Ambiente: matriz tática × defesa (clicar em "Mostrar a escada") | Rodrigo | 1:00 |
| 5 | Agente Scalper | Artur | 1:10 |
| 6 | Agente Plataforma | Gabriel | 1:00 |
| 7 | **Demo:** replay rodada a rodada e terminal | Fade | 1:50 |
| 8 | Contrafactuais e pergunta central | Artur | 1:10 |
| 9 | Modo LLM com guardrails | Fade | 0:50 |
| 10 | Limitações e melhorias | Gabriel | 0:50 |
| | **Total** | | **≈ 9:50** |

**Demonstração da execução.** No slide 7, mostre o terminal rodando:

```bash
cd trabalho2
uv run python -m flashsale --rodadas 12 --seed 42
```

As tabelas do `rich` aparecem rodada a rodada, com as justificativas. Depois, use o replay do slide para comentar as adaptações. Se quiser mostrar as evidências, abra `resultados/<execução>/relatorio.md` e o `evolucao.png`. Se o tempo apertar, use só o replay: ele lê o mesmo `eventos.jsonl`.
