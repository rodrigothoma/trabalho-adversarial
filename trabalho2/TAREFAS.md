# Divisão de Tarefas — Trabalho 2

> **Por que essa divisão importa:** a nota do T2 é **individual** (os 100 pontos), considerando a compreensão de cada integrante e suas **contribuições identificáveis no repositório**. Cada pessoa é dona de um módulo, faz commits com o próprio usuário do Git e precisa saber explicar o próprio módulo e o sistema como um todo no vídeo.

| Integrante | Módulo | Arquivos | Continua no T1 | Testes de aceite |
| :--- | :--- | :--- | :--- | :--- |
| **Fade** | Núcleo: contratos, orquestrador, integração Agno/Groq, evidências, relatório, CLI e testes de contrato | `flashsale/contratos.py`, `config.py`, `orquestrador.py`, `llm.py`, `evidencias.py`, `relatorio.py`, `__main__.py`, `fabrica.py`, `agentes/stubs.py`, `tests/test_contratos.py`, `tests/test_orquestrador.py` | Seções 3.2 e 4 (matriz 2x2 e arquitetura) | — (já entregue) |
| **Rodrigo** | Ambiente / Checkout | `flashsale/ambiente/checkout.py`, `defesas.py`, `populacao.py` | Seções 1, 2 e 3.1 (sistema, atores, pressupostos) | `tests/test_aceite_ambiente.py` |
| **Artur** | Agente Scalper (atacante) | `flashsale/agentes/scalper.py` | Seções 3.3 e 8 (modelo dinâmico, o que o atacante aprende) | `tests/test_aceite_scalper.py` |
| **Gabriel** | Agente Plataforma (defensora) | `flashsale/agentes/plataforma.py` | Seção 3.4 (ameaças, riscos, risco residual) | `tests/test_aceite_plataforma.py` |

Depois que os três módulos estiverem integrados, todos juntos: `tests/test_aceite_integracao.py`, rodada de experimentos, análise dos resultados e vídeo.

---

## 0. Antes de começar (todos)

### Preparar o ambiente

```bash
git fetch origin && git checkout dev && git pull
cd trabalho2
uv sync                                  # instala as dependências (Python 3.12 + Agno + Groq...)
uv run pytest -q                         # tudo verde; os testes de aceite aparecem como "skipped"
uv run python -m flashsale --rodadas 3   # roda a simulação (ainda com stubs)
```

Sem `uv`? Instale com `curl -LsSf https://astral.sh/uv/install.sh | sh`.

Para testar o modo LLM (opcional durante o desenvolvimento): `cp .env.example .env`, coloque sua `GROQ_API_KEY` (gratuita em console.groq.com) e rode `uv run python -m flashsale --modo llm`. **Nunca commite o `.env`** (ele já está no `.gitignore`).

### Como o sistema está organizado

1. **Leia `flashsale/contratos.py` inteiro.** Ele é o acordo entre os módulos: tipos de ações (`TaticaAtaque`, `ModoDefesa`), decisões (`DecisaoAtaque`, `DecisaoDefesa`), observações (`ObservacaoAtacante`, `ObservacaoDefensor`) e os `Protocol` que cada módulo implementa.
2. **Leia `flashsale/orquestrador.py`**, que é o ciclo **ação → resposta → observação → adaptação**. Você não precisa mexer nele.
3. **Leia `flashsale/agentes/stubs.py`.** Hoje o seu módulo é uma classe vazia que herda do stub. Sua tarefa é **substituir a classe inteira**, mantendo o nome:
   - Rodrigo: `AmbienteFlashSale` em `ambiente/checkout.py`
   - Artur: `AgenteScalperAdaptativo` em `agentes/scalper.py`
   - Gabriel: `AgentePlataformaAdaptativa` em `agentes/plataforma.py`
4. Todos os números econômicos (preços, custos de cada tática, custos e atrito de cada defesa) estão em **`flashsale/config.py`**. Use-os em vez de inventar constantes no seu módulo.

### Regras do jogo para o código

- **Não altere `contratos.py`, `orquestrador.py` nem os testes de outro módulo sem combinar no grupo.** Se precisar de um campo novo, peça ao Fade, porque mudar o contrato afeta todos os módulos.
- **Observabilidade parcial é requisito.** O Scalper nunca pode ler o modo de defesa e a Plataforma nunca pode ler `eh_bot`. Cada agente só usa o que recebe em `observar(...)`.
- **Nada de roteiro.** Nenhuma regra pode depender do número da rodada (proibido algo como `if rodada == 2: usar proxies`). As decisões têm de depender **do que foi observado**.
- **Reprodutibilidade:** toda aleatoriedade usa `random.Random(config.seed)` (nunca `random.random()` global).
- Docstrings e justificativas em português. As justificativas das decisões aparecem no relatório e no vídeo, então devem citar números (ex.: *"1.990 de 2.000 requisições receberam 429 → hipótese de rate limit por IP"*).

### Git

```bash
git fetch origin && git checkout dev && git pull
git checkout -b t2-<modulo>              # t2-ambiente | t2-scalper | t2-plataforma
# ... trabalhe em commits pequenos ...
git commit -m "feat(ambiente): implementa rate limit por IP com Retry-After"
git push -u origin t2-<modulo>           # e abra um Pull Request para a dev
```

**Fluxo de branches:** `dev` é a branch de integração do T2 (já tem o núcleo). Cada um cria a sua `t2-<modulo>` **a partir da `dev`** e abre o PR **para a `dev`**. Quando tudo estiver integrado e testado, a `dev` vai para a `main` (entrega final).

Use commits pequenos no padrão do T1 (`feat(...)`, `test(...)`, `docs(...)`, `fix(...)`), **com o seu usuário do Git**, porque é assim que a contribuição fica identificável. O PR só entra com `uv run pytest -q` verde.

### Pronto quando

- [ ] Os testes de aceite do seu módulo deixaram de ser `skipped` e passam.
- [ ] Os testes de contrato (`tests/test_contratos.py`) continuam passando.
- [ ] `uv run python -m flashsale` roda e o relatório mostra o seu módulo funcionando.
- [ ] Você escreveu a sua seção no `trabalho2/README.md` (indicada abaixo).
- [ ] Você sabe responder às perguntas do bloco "O que você precisa saber explicar".

---

## 1. Rodrigo — Ambiente / Checkout (`flashsale/ambiente/`)

**Objetivo:** simular o `POST /api/v1/checkout/orders` de uma rodada da flash sale. A mecânica do ambiente é o que torna a adaptação **real**: a eficácia de cada tática contra cada defesa precisa **emergir das regras do checkout**, e não de uma tabela "tática × defesa → resultado".

**Interface:** `AmbienteFlashSale(config).executar_rodada(rodada, ataque, defesa) -> ResultadoRodada` (ver o protocolo `Ambiente`).

### O que implementar

**1. `populacao.py`: gerar as `Requisicao` da rodada.** Valores sugeridos, que você pode ajustar:

| Origem | Quantidade | IP / rede | Conta | Chegada (ms) | JS | Resolve desafio | 2FA |
| :--- | :--- | :--- | :--- | :--- | :---: | :---: | :---: |
| Clientes legítimos | `config.humanos_por_rodada` (300) | residencial, 1 por pessoa; ~10% compartilham IP móvel (CGNAT), o que gera falsos positivos no rate limit | 1 por CPF; idade de 30–2000 dias, ~10% contas novas (< 7 dias) | 2000–5000 | ✔ | ~90% | ~95% |
| `FLOOD_IP_UNICO` | `intensidade` = nº de requisições | **1 IP de datacenter** | ~20 contas novas | 5–300 | ✘ | 0% | ✘ |
| `PROXIES_DISTRIBUIDOS` | `intensidade` = nº de proxies/contas | IPs residenciais distintos | contas novas (0–3 dias), 1 por proxy | 10–500 | ✘ | 0% | ✘ |
| `NAVEGADOR_HEADLESS` | `intensidade` = nº de navegadores | residenciais distintos | contas novas | 300–1500 | ✔ | ~85% (solver) | ✘ |
| `IDENTIDADES_REAIS` | `intensidade` = nº de identidades | residencial/móvel | **contas antigas de terceiros** (100–1500 dias) | 1500–4000 | ✔ | ~90% | ✔ |
| `DESISTIR` | 0 | — | — | — | — | — | — |

**2. `defesas.py`: o pipeline dos 4 modos.** Cada modo devolve um `Atendimento` (requisição + `RespostaHTTP`) por requisição:

| Modo | Mecânica | Respostas |
| :--- | :--- | :--- |
| `FIFO` | ordena por `chegada_ms`; os primeiros N compram | 200 / 409 |
| `RATE_LIMIT_IP` | conta as requisições por IP em ordem de chegada; acima de `defesa.parametro` (padrão 5) é bloqueado | 429 com header `Retry-After`; humanos atrás de CGNAT podem ser bloqueados (falso positivo) |
| `FILA_POW_TOKEN` | quem não executa JS cai na sala de espera e não obtém token; quem executa JS resolve o PoW com `prob_resolver_desafio`; quem passa recebe **posição aleatória na fila**, o que anula a vantagem de velocidade | 302 (redirecionado à fila), 403 (sem token/desafio falhou), 200 / 409 |
| `SORTEIO_IDENTIDADE` | inscrição na janela; **1 por CPF**; sem 2FA → 401; sorteio ponderado pelo histórico (ex.: peso 0,2 para contas < 7 dias e 1,0 para as demais); sorteia N vencedores sem reposição | 200 (sorteado), 202 (inscrito, não sorteado), 401; **avisos públicos** como "venda por sorteio", "2FA obrigatório" e "1 por CPF" |

- **Atrito:** antes do pipeline, cada humano desiste com `config.perfis_defesa[modo].prob_desistencia_humano` (entra em `humanos_desistentes`). Humanos barrados com 429/403/401 entram em `humanos_bloqueados`.
- **Estoque atômico:** nunca venda mais que `config.estoque_por_rodada` (o orquestrador verifica isso e aborta se houver overselling).

**3. `checkout.py`: `AmbienteFlashSale.executar_rodada`.** Gera a população, aplica a defesa e monta o `ResultadoRodada`:
- `ObservacaoAtacante`: **somente as requisições dos bots**, com contagem por status, `retry_after_visto`, `redirecionado_para_fila`, `avisos_publicos`, `unidades_obtidas`, `custo = config.custo_tatica(...)` e `receita = unidades × config.margem_por_unidade`.
- `ObservacaoDefensor`: telemetria de **todo** o tráfego, **sem usar `eh_bot`**. Inclui concentração do IP mais ativo, contas por IP, fração de datacenter, fração de contas novas, taxa de sucesso no desafio, fração de vendas suspeitas (contas novas, datacenter ou IP compartilhado), `reclamacoes` (ex.: ~30% dos humanos que não compraram, com ruído) e `custo_operacional` do modo.
- `amostra_atendimentos`: umas 5–10 requisições/respostas de exemplo (aparecem nas evidências).
- Os `avisos_publicos` entram no prompt do LLM do Scalper, que é texto do defensor dentro do prompt do atacante. Há um guardrail de entrada contra *prompt injection* nesse canal, então mantenha os avisos curtos e factuais (ex.: "venda por sorteio entre inscritos").

**Critérios de aceite:** `tests/test_aceite_ambiente.py`. Entre eles: FIFO deixa o flood dominar; o rate limit barra o flood com 429 mas não segura proxies; a fila barra scripts sem JS; headless passa pela fila; o sorteio neutraliza headless; identidades reais ainda obtêm algo (risco residual); e a telemetria distingue flood de proxies.

**README (sua seção):** "Ambiente e mecânica do checkout". Explique a tabela da população, os 4 modos, as respostas HTTP e por que a eficácia emerge da mecânica. Ligue com os pressupostos do T1 §3.1 (identidade única e latência justa) e mostre onde cada um é quebrado no código.

**O que você precisa saber explicar no vídeo:**
- Por que o FIFO favorece o bot (pressuposto da latência justa).
- Como o rate limit gera 429 e por que proxies o contornam.
- Por que a fila com posição aleatória anula a velocidade.
- Como o sorteio + 2FA + 1/CPF ataca o pressuposto da identidade única.
- O que cada lado consegue observar e por que o Scalper não vê o modo de defesa.

---

## 2. Artur — Agente Scalper (`flashsale/agentes/scalper.py`)

**Objetivo:** o operador de scalper bots, que maximiza o lucro de revenda. Ele observa só os sinais externos (status HTTP, Retry-After, redirecionamentos, avisos públicos e o próprio resultado), forma hipóteses sobre a defesa e troca de tática quando a atual deixa de compensar.

**Interface:** o protocolo `AgenteScalper`, com `observar`, `decidir_por_regras`, `validar`, `contexto_llm`, `instrucoes_llm` e `ferramentas_llm`.

### O que implementar (regras de decisão explícitas)

1. **Memória:** a lista de `ObservacaoAtacante` recebidas.
2. **Crenças de eficácia:** para cada tática, quantas unidades você espera obter.
   - Comece com priors otimistas para as táticas mais "baratas", por exemplo: flood 90, proxies 70, headless 50, identidades reais 20.
   - Atualize por **média móvel exponencial** quando a tática é usada: `crença = α·obtido + (1−α)·crença`, com α ≈ 0,6.
3. **Regras sinal → hipótese** (explícitas e registradas na justificativa):
   - Muitos **429** ou `Retry-After` → hipótese de "rate limit por IP" → penalizar as táticas concentradas (flood).
   - Muitos **302/403** ou `redirecionado_para_fila` → hipótese de "fila exige JS/token" → penalizar flood e proxies, que não executam JS.
   - Avisos de **sorteio/2FA** ou respostas **401** → hipótese de "identidade verificada" → penalizar flood, proxies e headless.
4. **Lucro esperado:** `crença(t) × config.margem_por_unidade − config.custo_tatica(t, intensidade)`.
5. **Escolha:** a tática de maior lucro esperado dentro de `config.orcamento_scalper_por_rodada`. Se o maior lucro esperado for ≤ 0, escolha **`DESISTIR`**: é a decisão econômica do T1 §8.
6. **Reavaliação (opcional, recomendado):** se a defesa relaxar, o Scalper deve conseguir perceber. Por exemplo: depois de K rodadas com uma hipótese sem nova confirmação, testar de novo uma tática barata. Use `random.Random(config.seed)` se houver sorteio.
7. **`validar(proposta)`:** rejeita propostas acima do orçamento ou da `intensidade_maxima`. Ele vira automaticamente o **guardrail de saída** (`post_hook`) do Agent Agno do Scalper (ver `flashsale/guardrails.py`). É o que impede o LLM de "trapacear" as regras. Explique no README quais regras você colocou aqui.
8. **`instrucoes_llm()`:** o system prompt do Agent Agno do Scalper, com o objetivo, as táticas e seus custos, o significado de cada sinal e as restrições.
9. **`ferramentas_llm()`:** inclui `estimar_lucro(tatica: str) -> dict`, com crença, custo e lucro esperado, e **docstring** (o Agno usa a docstring como descrição da tool). Você pode criar outras.
10. **`contexto_llm()`:** crenças atuais, hipóteses ativas e orçamento, para o prompt.

**Critérios de aceite:** `tests/test_aceite_scalper.py`. Entre eles: começa com flood; mantém o flood quando ele dá lucro; muda após 429 citando o sinal na justificativa; responde à fila com headless; desiste quando nada compensa; respeita o orçamento; expõe `estimar_lucro`.

**README (sua seção):** "Agente Scalper". Inclua a tabela de regras sinal → hipótese → nova tática, a fórmula do lucro esperado e a regra de desistência. Escreva também a subseção da análise dos resultados sobre **como e por que o Scalper se adaptou** em cada rodada da execução canônica.

**O que você precisa saber explicar no vídeo:**
- Por que o flood é a estratégia dominante no início (matriz do T1).
- Como o Scalper infere a defesa sem vê-la.
- Como a crença muda com a EMA.
- Quando ele desiste.
- A diferença entre a decisão das regras e a do LLM (veja a tabela "LLM × regras" do relatório em `--modo llm`).

---

## 3. Gabriel — Agente Plataforma (`flashsale/agentes/plataforma.py`)

**Objetivo:** a plataforma defensora, que maximiza a justiça distributiva sem exagerar no atrito e no custo. Ela vê só a telemetria agregada (nunca sabe ao certo quem é bot), escala a defesa quando há indício de ataque e **reduz a defesa quando a ameaça some**, porque contra compra manual o melhor é o checkout direto (B1 é a melhor resposta a A2 na matriz do T1).

**Interface:** o protocolo `AgentePlataforma`.

### O que implementar (regras de decisão explícitas)

1. **Escore de ameaça (0–1)** a partir de `ObservacaoDefensor`. Combine os indícios: `concentracao_top_ip`, `fracao_datacenter`, `fracao_contas_novas`, `contas_por_ip_max`, `fracao_vendas_suspeitas` e a fração de respostas de bloqueio (429/302/403/401).
2. **Distinguir os três estados:**
   - **ameaça ativa:** vendas suspeitas altas, ou seja, a defesa atual está perdendo;
   - **ameaça contida:** muitos bloqueios, mas vendas suspeitas baixas, ou seja, a defesa está funcionando;
   - **sem ameaça:** tráfego "normal".
3. **Regras:**
   - **Ameaça ativa → escalar**, escolhendo a defesa pelo **padrão** observado:
     - tráfego concentrado/datacenter → `RATE_LIMIT_IP`;
     - tráfego distribuído com muitas contas novas → `FILA_POW_TOKEN`;
     - desafios sendo resolvidos com as vendas suspeitas ainda altas → `SORTEIO_IDENTIDADE`.

     Nunca fique no mesmo nível se ele está perdendo.
   - **Ameaça contida → manter.**
   - **Sem ameaça por 2 rodadas seguidas → reduzir um nível** (menos atrito e custo).
4. **Objetivo para justificar:** `utilidade = justiça_estimada − λ·atrito_estimado − custo_normalizado`, com λ = `config.peso_atrito`. A justiça estimada vem de `1 − fracao_vendas_suspeitas`, e o atrito, das reclamações.
5. **`validar(proposta)`:** por exemplo, não pular direto de FIFO para sorteio sem evidência, ou não relaxar no meio de uma ameaça ativa. Ele vira automaticamente o **guardrail de saída** (`post_hook`) do Agent Agno da Plataforma. Explique as regras escolhidas.
6. **`instrucoes_llm()`, `ferramentas_llm()`** (inclui `avaliar_ameaca() -> dict`, com escore, componentes e recomendação, e **docstring**) e **`contexto_llm()`**.

**Critérios de aceite:** `tests/test_aceite_plataforma.py`. Entre eles: começa em FIFO; escala diante de flood; vai além do rate limit quando o tráfego se distribui; mantém a defesa que funciona; relaxa quando a ameaça some; expõe `avaliar_ameaca`.

**README (suas seções):**
- **"Agente Plataforma":** escore, regras e trade-off justiça × atrito.
- **"Limitações, risco residual e melhorias":** o que a simulação simplifica, por que identidades reais continuam sendo risco residual (T1 §3.4) e o que melhoraria (API real, aprendizado por reforço, mais rodadas).
- **"Declaração de uso de IA"** (atualize a do T1).

**O que você precisa saber explicar no vídeo:**
- Como a Plataforma infere o ataque sem ver `eh_bot`.
- Por que escalar tem custo (falsos positivos, desistência).
- Por que relaxar também é uma decisão racional.
- Onde surge a corrida armamentista nos resultados.

### Progresso verificado da Plataforma

- Agente implementado com escore de ameaça, classificação em três estados,
  adaptação por telemetria, validação de propostas e interface com o LLM.
  As seções 5.3, 7 e 9 do README foram atualizadas.
- `uv run pytest -q tests/test_aceite_plataforma.py tests/test_contratos.py`
  passou com **62 testes**, incluindo os **seis aceites da Plataforma**
  executados integralmente.
- Alterações locais na `t2-plataforma`, aguardando revisão de Gabriel antes do
  commit. A branch `gabriel` foi preservada. O PR previsto é de
  `t2-plataforma` para `dev` e ainda precisa ser aberto.
- O checkout do Rodrigo e o Scalper do Artur ainda são stubs nesta branch.
  O checkout tem implementação na branch separada `t2-ambiente`. O aceite
  integrado, a análise assinada da seção 6.3 e os resultados da demonstração
  dependem da integração dos dois módulos.

### Pontos da fala de Gabriel

1. Mostrar por que a Plataforma começa em FIFO e quais sinais agregados ela
   consegue ver. Explicar como vendas suspeitas, concentração e intervenções
   distinguem ameaça ativa, ameaça contida e demanda normal.
2. Explicar a passagem para limite por IP diante de tráfego concentrado e para
   fila diante de tráfego distribuído com contas novas. Na fila, 403 sinaliza
   falha no desafio ou token. No sorteio, sinaliza inscrição duplicada.
3. Explicar por que manter uma defesa eficaz e por que reduzir um nível
   após duas observações normais. Relacionar a proteção do estoque ao custo
   operacional e ao atrito de quem é bloqueado ou desiste. Distinguir as
   reclamações por requisição usadas pelo agente do atrito medido no relatório.
4. Na demonstração integrada, apontar uma troca de defesa e a reação seguinte
   do Scalper, se observada. Comparar justiça, atrito e custo com o cenário de
   defesa fixa, usando os valores obtidos na execução.

---

## 4. Fade — Núcleo e integração

**Já entregue** (branch `t2-nucleo`):
- contratos, configuração e stubs;
- orquestrador do ciclo ação → resposta → observação → adaptação;
- integração com o Agno (um `Agent` por lado, Groq, `output_schema`, tools, validação pelas regras e fallback);
- mecanismos de controle (`flashsale/guardrails.py`): guardrail de saída (`post_hook`) que aplica o `validar` de cada agente e guardrail de entrada (`pre_hook`) contra injeção de prompt pelos avisos públicos;
- registro de evidências (`eventos.jsonl`), relatório Markdown com gráficos e CLI com contrafactuais (`--defensor-estatico`, `--atacante-estatico`, `--experimentos`);
- testes de contrato e de aceite.

**Depois dos PRs dos módulos:**
- integração e ajuste fino da calibragem em `config.py`, junto com o dono de cada módulo;
- execução canônica (regras, seed 42) e execução com LLM, commitadas em `resultados/exemplo/`;
- bateria de experimentos (`--experimentos`);
- seção "Resultados" e a resposta consolidada à **pergunta central** no README;
- roteiro do vídeo.

**O que você precisa saber explicar no vídeo:**
- A arquitetura e os contratos.
- Por que as decisões são simultâneas.
- Como o LLM é usado sem abrir mão de regras explícitas (validação e fallback).
- Como os contrafactuais provam que a adaptação não é roteirizada.

---

## 5. Juntos — fechamento

1. `uv run pytest -q`: **todos** os testes passam, inclusive `test_aceite_integracao.py`.
2. `uv run python -m flashsale --experimentos` e `uv run python -m flashsale --modo llm`, com os resultados revisados em grupo.
3. Cada um escreve a sua subseção de **análise dos resultados** no README, assinada.
4. **Vídeo:** cada integrante apresenta o próprio módulo e um trecho da demonstração. Sugestão de ordem:
   1. Rodrigo: escopo e ambiente;
   2. Artur: o Scalper se adaptando;
   3. Gabriel: a Plataforma respondendo, atrito e limitações;
   4. Fade: arquitetura, LLM × regras, contrafactuais e a resposta à pergunta central.

**Prazos:** _a combinar no grupo_ (preencher aqui).

| Etapa | Responsável | Prazo |
| :--- | :--- | :--- |
| PR `t2-ambiente` | Rodrigo | |
| PR `t2-scalper` | Artur | |
| PR `t2-plataforma` | Gabriel | |
| Integração + experimentos | Fade | |
| Análise no README | Todos | |
| Gravação do vídeo | Todos | |
