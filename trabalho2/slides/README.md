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

## Roteiro do vídeo

O roteiro completo está em [`ROTEIRO.md`](ROTEIRO.md). Ele traz a ordem dos slides, quem fala, o tempo de cada trecho (10 min no total), as falas e os comandos da demonstração no terminal. As mesmas falas estão nas notas dos slides (tecla `S`).
