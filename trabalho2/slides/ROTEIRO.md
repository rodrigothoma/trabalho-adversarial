# Roteiro do vídeo — Trabalho 2 (≈ 10 min)

Cada integrante grava o seu bloco de slides, em sequência, e depois juntamos tudo. A execução no terminal é gravada à parte pelo Fade e encaixada na edição dentro do slide 5; o replay do slide continua sendo usado para explicar as rodadas. Os nomes não aparecem nos slides: coloquem na edição quando cada pessoa começar a falar. As falas também estão nas notas de cada slide (tecla `S` abre a janela do apresentador).

## Resumo por integrante

| Integrante | Slides | Tempo total |
| :--- | :--- | :---: |
| Rodrigo | 1 a 3 | 2:10 |
| Fade | 4 a 6 (com o terminal) | 3:30 |
| Artur | 7 e 8 | 2:10 |
| Gabriel | 9 a 11 | 2:10 |
| **Total** | 11 slides | **10:00** |

## Sequência

| # | Tempo | Slide | Quem |
| :---: | :---: | :--- | :--- |
| 1 | 0:00–0:20 | 1. Capa | Rodrigo |
| 2 | 0:20–1:10 | 2. Do T1 ao T2 | Rodrigo |
| 3 | 1:10–2:10 | 3. Ambiente | Rodrigo |
| 4 | 2:10–3:00 | 4. Arquitetura | Fade |
| 5 | 3:00–5:00 | 5. Demonstração: terminal e replay | Fade |
| 6 | 5:00–5:40 | 6. Modo LLM e guardrails | Fade |
| 7 | 5:40–6:50 | 7. Agente Scalper | Artur |
| 8 | 6:50–7:50 | 8. Contrafactuais e pergunta central | Artur |
| 9 | 7:50–9:10 | 9. Agente Plataforma | Gabriel |
| 10 | 9:10–9:55 | 10. Limitações e melhorias | Gabriel |
| 11 | 9:55–10:00 | 11. Encerramento | Gabriel |

## Demonstração no terminal (Fade)

```bash
cd trabalho2
uv sync            # uma vez
clear
```

- Terminal com fonte grande e janela larga (≥ 140 colunas), para as tabelas não quebrarem.
- Gravar os dois trechos de terminal separados e encaixar na edição nos pontos marcados com **[TERMINAL]** no slide 5.
- Slides: abrir `slides/index.html` em tela cheia (`F`). Antes de gravar o slide 5, clicar em **↺ Início** no replay.

| Trecho | Momento | Comando | O que mostrar |
| :--- | :--- | :--- | :--- |
| 1 | início do slide 5 (3:00) | `uv run python -m flashsale --rodadas 12 --seed 42` | Rolar até as rodadas 1 e 2: tabela de decisões, "Scalper observa" com `429: 1995` e a linha "Adaptação após a rodada 2: Scalper flood_ip_unico → proxies_distribuidos". |
| 2 | fim do slide 5 (≈ 4:40) | `COLUMNS=150 uv run python -m flashsale --rodadas 5 --defensor-estatico fifo \| grep "Adaptação após"` | Cinco linhas com "Scalper flood_ip_unico (mantém)": sem defesa que reaja, o Scalper não muda. |

Se der algum problema no terminal, o replay do slide 5 e a tabela do slide 8 usam os mesmos dados da execução commitada em `resultados/exemplo/`.

## Falas

Os trechos entre colchetes são ações (clicar, trocar para o terminal), não fazem parte da fala.

### Slide 1 — Capa · **Rodrigo** · 0:00–0:20

Olá! Somos Rodrigo, Fade, Artur e Gabriel. Neste Trabalho 2, transformamos em código o sistema adversarial que analisamos no Trabalho 1: a disputa entre um operador de scalper bots e uma plataforma de e-commerce durante uma flash sale.

### Slide 2 — Do T1 ao T2 · **Rodrigo** · 0:20–1:10

Mantivemos o recorte do T1: o endpoint de checkout e a ameaça prioritária A1, o flood automatizado. De um lado, o Scalper quer comprar o máximo de unidades para revender, com 700 reais de margem por unidade. Do outro, a Plataforma quer que o estoque chegue a clientes legítimos, com pouco atrito e pouco custo. Em cada rodada, 300 pessoas disputam 100 unidades. O Scalper escolhe entre flood de um IP, proxies distribuídos, navegador headless, identidades reais ou desistir. A Plataforma escolhe entre FIFO, rate limit, fila com prova de trabalho e sorteio com 2FA, os mesmos quatro modos de defesa do T1. À direita estão os requisitos do enunciado, e ao longo da apresentação mostramos onde cada um aparece.

### Slide 3 — Ambiente · **Rodrigo** · 1:10–2:10

Eu implementei o ambiente, que gera, a cada rodada, os 300 clientes e os bots da tática escolhida. Cada requisição tem IP, conta, CPF, tempo de chegada, se executa JavaScript e se tem 2FA. As defesas são um pipeline sobre essas propriedades: o rate limit conta requisições por IP, a fila manda quem não executa JavaScript para a sala de espera e o sorteio limita uma unidade por CPF e exige 2FA. Esta matriz não foi digitada: ela foi medida rodando o ambiente em 30 seeds. [CLICAR em "Mostrar a escada"] Cada defesa barra a tática anterior, mas é contornada pela seguinte. O rate limit pega o flood, mas não os proxies. A fila pega os proxies, mas o headless passa em parte. O sorteio pega o headless, mas as identidades reais continuam passando. E vejam a última linha: o atrito para os clientes sobe de zero para 20%. É essa escada que dá motivo para os dois lados se adaptarem.

### Slide 4 — Arquitetura · **Fade** · 2:10–3:00

Agora, como as peças se conectam. Um orquestrador roda o ciclo pedido no enunciado. Primeiro, os dois agentes aplicam ao mesmo tempo a decisão da rodada anterior. Ninguém vê a jogada do outro, como no jogo 2x2 do T1. Depois, o ambiente que o Rodrigo mostrou executa o checkout e responde com códigos HTTP. O ponto central é a observação parcial: o Scalper só vê as respostas às próprias requisições e os avisos públicos da loja, e a Plataforma só vê telemetria agregada e nunca sabe quem é bot. Um teste automatizado garante isso. Por fim, cada lado decide a próxima rodada a partir do que viu. Eu escrevi esses contratos e o orquestrador, e cada colega implementou o seu módulo contra essas interfaces. Tudo fica registrado em JSONL, num relatório e em gráficos.

### Slide 5 — Demonstração: terminal e replay · **Fade** · 3:00–5:00

[TERMINAL, trecho 1] Vamos ver o protótipo rodando: uv run python -m flashsale, com 12 rodadas e seed 42. Cada rodada mostra as decisões com justificativa, o que cada lado observou e a linha de adaptação. Na rodada 1, o flood leva as 100 unidades, e a Plataforma muda para rate limit. Na rodada 2, o Scalper recebe 1.995 respostas 429 e troca para proxies. [VOLTAR AO SLIDE] No replay, com os mesmos dados do eventos.jsonl, dá para acompanhar tudo. [AVANÇAR até a rodada 6] Os proxies passam pelo rate limit e a Plataforma sobe para a fila. O Scalper lê o aviso de prova de trabalho e vai de headless, que leva 34 unidades. A Plataforma vai para o sorteio, e ao Scalper só restam as identidades reais. Cada lado reage à jogada anterior do outro: é a corrida armamentista do T1, agora sem roteiro. [AVANÇAR até a rodada 12] E aparece algo que o T1 não previa. Sem ameaça visível, a Plataforma reduz para a fila, para economizar. O Scalper percebe pelo aviso e volta ao headless, e a Plataforma detecta e volta ao sorteio. A disputa fica oscilando. [TERMINAL, trecho 2] Para provar que isso não é roteiro, rodamos a mesma seed com a Plataforma fixa em FIFO: o Scalper mantém o flood em todas as rodadas, porque nada o obriga a mudar.

### Slide 6 — Modo LLM e guardrails · **Fade** · 5:00–5:40

Os agentes também podem decidir com LLM. Com a opção modo llm, cada um vira um Agent do Agno usando o Groq. O LLM recebe a observação, chama a tool do próprio agente e devolve uma decisão estruturada. Antes, um guardrail barra injeção de prompt, o que importa aqui, porque o Scalper lê avisos escritos pelo adversário. Depois, as regras do agente validam a proposta. Se ela violar o orçamento ou pular etapas, vale a regra, e isso fica registrado. Nesta execução real, as 14 propostas foram aceitas e coincidiram com as regras.

### Slide 7 — Agente Scalper · **Artur** · 5:40–6:50

Eu implementei o Scalper. Ele não sabe qual defesa está ativa: ele infere. Para cada tática, guarda uma crença de quantas unidades ela rende, atualizada por média móvel a cada rodada. Os sinais HTTP viram uma hipótese, como mostra esta tabela. Muitos 429 com Retry-After indicam rate limit. Um 302 com o aviso de sala de espera indica fila. Um 401 com os avisos de sorteio indica verificação de identidade. A hipótese penaliza as táticas que aquela defesa pega, e ele escolhe a de maior lucro esperado: as unidades estimadas vezes 700, menos o custo da tática. Se nenhuma dá lucro, ele desiste, que é a decisão econômica do T1. Mas, depois de duas rodadas parado, ele sonda com o flood, que é barato, para ver se a defesa relaxou. Cada decisão sai com uma justificativa, como esta da rodada 2, que apareceu na demonstração: 1.995 respostas 429 levaram à hipótese de rate limit e à troca para os proxies.

### Slide 8 — Contrafactuais e pergunta central · **Artur** · 6:50–7:50

Para mostrar que a adaptação é real, rodamos a mesma seed desligando a adaptação de um dos lados. Cada faixa mostra as táticas e os modos, rodada a rodada. Como o Fade mostrou no terminal, contra a Plataforma fixa em FIFO o Scalper nunca muda. Contra o sorteio fixo, ele pula etapas e vai direto para as identidades reais. Com o Scalper fixo no flood, a Plataforma para no rate limit e gasta 5.500 reais, em vez de 43 mil. Então, respondendo à pergunta central: as decisões de um agente influenciam o outro pelo que o outro passa a observar. Cada lado muda porque o outro mudou. E a defesa não elimina o ataque: o lucro do Scalper por rodada cai de 70 mil para poucos mil reais, mas o custo e o atrito da defesa sobem.

### Slide 9 — Agente Plataforma · **Gabriel** · 7:50–9:10

Eu implementei a Plataforma. Ela também não vê a tática, só telemetria: a concentração no IP mais ativo, o tráfego de datacenter, as contas novas, as vendas suspeitas e quantas respostas o modo atual bloqueou. Isso vira um escore com estes pesos, e a política classifica a situação em três estados. Com 35% ou mais de vendas suspeitas, a ameaça é ativa e ela sobe pelo menos um nível. Se a defesa atual está trabalhando, com muitas intervenções, ela mantém o modo. E, depois de duas rodadas sem ameaça, ela reduz um nível, porque defesa forte custa caro e atrapalha os clientes. Foi essa regra que vimos na demonstração: nas rodadas 7 e 8, as identidades reais pareciam clientes legítimos, ela reduziu para a fila e precisou de uma rodada para detectar a volta do headless. Calibramos o limiar de 35% rodando o cenário sem nenhum bot em 100 seeds. O pior caso foi 31%, então ela não escala contra tráfego legítimo.

### Slide 10 — Limitações e melhorias · **Gabriel** · 9:10–9:55

Para fechar, as limitações. É uma simulação em processo, sem carga real, e os custos são ilustrativos. O risco residual é o mesmo do T1: identidades reais passam pelas verificações e seguem levando de 16 a 24 unidades por rodada. No modo LLM, o guardrail da Plataforma só aceita a decisão das regras, então o LLM dela não tem autonomia de fato. Como próximos passos, queremos rodar muitas seeds, testar contra uma API real e comparar esta política com aprendizado por reforço. O código, as evidências e a análise estão no repositório.

### Slide 11 — Encerramento · **Gabriel** · 9:55–10:00

Obrigado pela atenção!
