# Roteiro do vídeo — Trabalho 2 (≈ 9:30 min)

Cada integrante grava o seu bloco de slides, em sequência, e depois juntamos tudo. A execução no terminal é gravada à parte pelo Fade e encaixada na edição dentro do slide 5; o replay do slide continua sendo usado para explicar as rodadas. Os nomes não aparecem nos slides: coloquem na edição quando cada pessoa começar a falar. As falas também estão nas notas de cada slide (tecla `S` abre a janela do apresentador).

## Resumo por integrante

| Integrante | Slides | Tempo |
| :--- | :--- | :---: |
| Rodrigo | 1 a 3 | 2:25 |
| Fade | 4 a 6 (com o terminal) | 3:25 |
| Artur | 7 e 8 | 1:55 |
| Gabriel | 9 a 11 | 1:45 |
| **Total** | 11 slides | **9:30** |

## Sequência

| Tempo | Slide | Quem |
| :---: | :--- | :--- |
| 0:00–0:20 | 1. Capa | Rodrigo |
| 0:20–1:15 | 2. Do T1 ao T2 | Rodrigo |
| 1:15–2:25 | 3. Ambiente | Rodrigo |
| 2:25–3:15 | 4. Arquitetura | Fade |
| 3:15–5:10 | 5. Demonstração: terminal e replay | Fade |
| 5:10–5:50 | 6. Modo com IA e travas de segurança | Fade |
| 5:50–6:50 | 7. Agente Scalper | Artur |
| 6:50–7:45 | 8. Testes do tipo "e se" e pergunta central | Artur |
| 7:45–8:45 | 9. Agente Plataforma | Gabriel |
| 8:45–9:25 | 10. Limitações e melhorias | Gabriel |
| 9:25–9:30 | 11. Encerramento | Gabriel |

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
| 1 | início do slide 5 | `uv run python -m flashsale --rodadas 12 --seed 42` | Rolar até as rodadas 1 e 2: tabela de decisões, "Scalper observa" com `429: 1995` e a linha "Adaptação após a rodada 2: Scalper flood_ip_unico → proxies_distribuidos". |
| 2 | fim do slide 5 | `COLUMNS=150 uv run python -m flashsale --rodadas 5 --defensor-estatico fifo \| grep "Adaptação após"` | Cinco linhas com "Scalper flood_ip_unico (mantém)": com a loja parada, o cambista não muda. |

Se der algum problema no terminal, o replay do slide 5 e a tabela do slide 8 usam os mesmos dados da execução commitada em `resultados/exemplo/`.

## Falas

Os trechos entre colchetes são ações (clicar, trocar para o terminal) e não fazem parte da fala. Os tempos são estimados pelo tamanho de cada fala, em ritmo calmo.

### Slide 1 — Capa · **Rodrigo** · 0:00–0:20

Oi, pessoal! Nós somos o Rodrigo, o Fade, o Artur e o Gabriel. No primeiro trabalho, a gente analisou uma disputa entre cambistas virtuais e uma loja online durante uma promoção relâmpago. Agora, no Trabalho 2, a gente transformou essa análise em um programa que funciona de verdade.

### Slide 2 — Do T1 ao T2 · **Rodrigo** · 0:20–1:15

A ideia é simples. Imagine uma flash sale: um produto com desconto, poucas unidades e muita gente tentando comprar ao mesmo tempo. Nesse cenário existem dois lados. De um lado está o Scalper, que é o cambista. Ele usa robôs para comprar o máximo possível e revender mais caro, ganhando 700 reais em cada unidade. Do outro lado está a Plataforma, que é a loja. Ela quer que o produto chegue às pessoas de verdade, sem atrapalhar quem compra normalmente e sem gastar demais com proteção. Em cada rodada, 300 pessoas disputam 100 unidades. O cambista pode trocar de estratégia, e a loja pode trocar de defesa, usando as mesmas opções que levantamos no Trabalho 1. À direita estão os requisitos do trabalho, e vamos mostrando cada um ao longo da apresentação.

### Slide 3 — Ambiente · **Rodrigo** · 1:15–2:25

Aqui está o ambiente, que é a loja simulada. Em cada rodada, ele cria as 300 pessoas e os robôs do cambista. Cada pedido de compra tem informações como o endereço de internet, a conta, o CPF, quanto tempo demorou para chegar e se a pessoa usa verificação em duas etapas. As defesas usam essas informações. O limite por IP barra quem manda pedidos demais do mesmo endereço. A fila de espera barra quem não é um navegador de verdade. E o sorteio libera só uma compra por CPF e pede verificação em duas etapas. Esta tabela mostra quantas unidades os robôs conseguem em cada combinação. [CLICAR em "Mostrar a escada"] O mais interessante é essa escada: cada defesa resolve o ataque anterior, mas o ataque seguinte consegue passar por ela. E isso tem um custo. Na última linha, dá para ver que, quanto mais forte a defesa, mais clientes de verdade são atrapalhados, chegando a 20%. É por isso que os dois lados têm motivo para mudar de estratégia.

### Slide 4 — Arquitetura · **Fade** · 2:25–3:15

Agora, como o programa funciona por dentro. Ele roda em rodadas, e cada rodada tem quatro passos. Primeiro, o cambista e a loja fazem a sua jogada ao mesmo tempo, sem saber o que o outro escolheu. Depois, a loja simulada processa os pedidos e responde, do mesmo jeito que um site de verdade responderia. Em seguida, cada lado vê o resultado, mas só a sua parte. O cambista só vê as respostas que os robôs dele receberam e os avisos que aparecem no site. A loja só vê números gerais do tráfego e nunca sabe com certeza quem é robô. Por fim, cada um decide o que fazer na próxima rodada com base no que viu. Tudo isso fica registrado em arquivos, como prova do que aconteceu.

### Slide 5 — Demonstração: terminal e replay · **Fade** · 3:15–5:10

[TERMINAL, trecho 1] Vamos ver o programa rodando, com 12 rodadas. Em cada rodada, ele mostra o que cada lado decidiu e por quê, o que cada um viu e o que vai mudar. Na primeira rodada, os robôs compram as 100 unidades, e a loja percebe que quase todo o tráfego vem de um único endereço. Então ela liga o limite por IP. Na segunda rodada, os robôs recebem quase 2 mil bloqueios, e o cambista troca de estratégia. [VOLTAR AO SLIDE] Aqui no slide dá para acompanhar melhor, com os mesmos dados. Vermelho são as unidades que foram para os robôs, e verde as que foram para pessoas. [AVANÇAR até a rodada 6] O cambista passa a usar vários endereços diferentes, e a loja responde com a fila de espera. Ele passa a usar navegadores automatizados, e a loja vai para o sorteio. No fim, só sobra para o cambista usar contas de pessoas reais. Ninguém programou essa sequência: cada lado está só reagindo ao que o outro fez na rodada anterior. [AVANÇAR até a rodada 12] E aparece uma coisa interessante. Quando a loja não vê mais ameaça, ela afrouxa a defesa para economizar. O cambista percebe e volta a atacar, e a loja percebe e aperta de novo. A disputa fica nesse vai e vem. [TERMINAL, trecho 2] E, para mostrar que não é um roteiro pronto, rodamos de novo com a loja parada, sem nunca mudar de defesa. Nesse caso, o cambista também nunca muda: ele só troca de estratégia quando a loja reage.

### Slide 6 — Modo com IA e travas de segurança · **Fade** · 5:10–5:50

Os dois lados também podem decidir usando inteligência artificial, com a ferramenta Agno e um modelo do Groq. A IA recebe o que o agente viu, pode consultar as contas dele e sugere a próxima jogada. Mas ela passa por duas travas de segurança. A primeira bloqueia textos que tentam manipular a IA, o que importa aqui, porque o cambista lê avisos escritos pela própria loja. A segunda confere a sugestão com as regras do agente: se ela estourar o orçamento, por exemplo, vale a decisão das regras. Num teste real, as 14 sugestões da IA foram aceitas e bateram com as regras.

### Slide 7 — Agente Scalper · **Artur** · 5:50–6:50

Agora, como o cambista decide. Ele não sabe qual defesa a loja está usando, então tenta descobrir pelas respostas que recebe. Se recebe muitos bloqueios por excesso de pedidos, conclui que é limite por IP. Se é mandado para uma sala de espera, conclui que é a fila. Se aparecem avisos de sorteio e de verificação em duas etapas, conclui que é o sorteio. Ele também guarda uma memória de quanto cada estratégia rendeu nas últimas rodadas. Com isso, faz uma conta simples: quantas unidades espera conseguir, vezes 700 reais, menos o custo da estratégia. E escolhe a que dá mais lucro. Se nenhuma der lucro, ele desiste. Mas, depois de duas rodadas parado, faz um teste barato para ver se a loja baixou a guarda. Cada decisão vem com uma explicação, como esta da rodada 2: quase 2 mil bloqueios fizeram ele concluir que era limite por IP e trocar de estratégia.

### Slide 8 — Testes do tipo "e se" e pergunta central · **Artur** · 6:50–7:45

Para ter certeza de que essa adaptação é real, fizemos testes do tipo "e se". Rodamos o mesmo cenário, mas travando um dos lados. Cada linha colorida mostra as escolhas rodada a rodada. Como vimos no terminal, se a loja nunca muda, o cambista também nunca muda. Se a loja já começa no sorteio, o cambista pula etapas e vai direto para as contas reais. E, se o cambista fica sempre na mesma estratégia, a loja para no limite por IP e gasta bem menos: 5.500 reais, em vez de 43 mil. Então, respondendo à pergunta do trabalho: cada lado muda porque o outro mudou o que ele consegue ver. E a defesa não acaba com o ataque. Ela deixa o ataque mais caro e menos lucrativo, mas também custa mais para a loja.

### Slide 9 — Agente Plataforma · **Gabriel** · 7:45–8:45

Agora, o lado da loja. Ela também não sabe quem é robô. Ela olha alguns números: quanto do tráfego vem de um único endereço, quanto vem de servidores, quantas contas são novas e quantas vendas parecem suspeitas. Esses números viram uma nota de ameaça, com estes pesos. A partir daí, a loja segue três regras simples. Se 35% ou mais das vendas parecem suspeitas, ela aumenta a defesa. Se a defesa atual está segurando o ataque, ela mantém. E, se passa duas rodadas sem sinal de ameaça, ela afrouxa um pouco, porque defesa forte custa caro e incomoda os clientes. Foi isso que vimos na demonstração: ela afrouxou, o cambista voltou, e ela precisou de uma rodada para perceber e apertar de novo. O limite de 35% foi testado só com pessoas de verdade comprando, em 100 cenários diferentes. O máximo foi 31%, então a loja não reage contra clientes normais.

### Slide 10 — Limitações e melhorias · **Gabriel** · 8:45–9:25

Para terminar, as limitações. Isso é uma simulação: não tem um site de verdade nem tráfego real, e os custos são valores que a gente definiu. O ponto fraco que continua é o mesmo do Trabalho 1. Quando o cambista usa contas de pessoas reais, ele parece um cliente normal e ainda consegue de 16 a 24 unidades por rodada. E, no modo com IA, a loja só pode confirmar o que as regras já decidiram. Como próximos passos, dá para testar mais cenários, usar um site de verdade e experimentar outras formas de aprendizado. O código e os resultados estão todos no repositório.

### Slide 11 — Encerramento · **Gabriel** · 9:25–9:30

Obrigado pela atenção!
