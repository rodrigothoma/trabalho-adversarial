<div align="center">

# Flash Sale × Scalper Bots
### Trabalho 2 — Implementação de um Sistema Adversarial com Agentes

<p align="center">
  <b>Engenharia de Software Adversarial</b><br>
  <i>Protótipo funcional do sistema modelado no <a href="../trabalho1/README.md">Trabalho 1</a></i>
</p>

</div>

> **Pergunta central:** *Como as decisões de um agente influenciam o comportamento do adversário nas rodadas seguintes?*

> 🎥 **Vídeo:** [YouTube](https://www.youtube.com/watch?v=e4fkzkbcbrU) (9:21). Os trechos de cada integrante estão na [seção 8](#8-contribuições-individuais).  
> 🖥️ **Slides interativos:** [`slides/`](slides/) (Reveal.js, com o *replay* da execução canônica) · [roteiro do vídeo](slides/ROTEIRO.md)  
> 📊 **Evidências commitadas:** [`resultados/exemplo/`](resultados/exemplo/)

---

## 1. Escopo

Implementamos **uma única interação adversarial** do Trabalho 1: a disputa pelo endpoint de checkout `POST /api/v1/checkout/orders` de uma *flash sale* com estoque limitado. Ela corresponde à ameaça prioritária **A1 — Flood Automatizado no Checkout** (risco 9 no T1 §3.4), com a criação de múltiplas identidades (A2) como caminho de adaptação do atacante.

| Elemento | No protótipo |
| :--- | :--- |
| **Agente atacante** | **Scalper**: quer capturar o máximo de unidades para revender com ágio |
| **Agente defensor** | **Plataforma**: quer distribuir o estoque a clientes legítimos com o mínimo de atrito e custo |
| **Contexto (não estratégico)** | 300 clientes legítimos por rodada disputando 100 unidades |
| **Rodada** | uma "onda" da flash sale: as escolhas dos dois agentes são aplicadas ao checkout, que devolve respostas HTTP simuladas |
| **Ações do Scalper** | `flood_ip_unico`, `proxies_distribuidos`, `navegador_headless`, `identidades_reais`, `desistir` |
| **Ações da Plataforma** | `fifo`, `rate_limit_ip`, `fila_pow_token`, `sorteio_identidade` (os `DEFENSE_MODE` 0–3 do T1 §4) |

**Fora do escopo:** servidor HTTP real, pagamentos, reserva de carrinho (A3) e qualquer ataque a sistemas reais. O checkout é simulado em processo, o que dá reprodutibilidade (seed) e foco nos agentes.

## 2. Arquitetura dos agentes

```mermaid
flowchart LR
    subgraph Agentes
        S["Agente Scalper<br/>crenças + regras explícitas<br/>(+ Agent Agno opcional)"]
        P["Agente Plataforma<br/>escore de ameaça + regras explícitas<br/>(+ Agent Agno opcional)"]
    end
    O["Orquestrador<br/>ação → resposta → observação → adaptação"]
    A["Ambiente: checkout simulado<br/>população humanos/bots + pipeline de defesas<br/>estoque sem overselling"]
    E["Evidências<br/>eventos.jsonl + relatorio.md + gráficos"]

    S -- "tática (DecisaoAtaque)" --> O
    P -- "modo de defesa (DecisaoDefesa)" --> O
    O -- "executar_rodada" --> A
    A -- "ObservacaoAtacante<br/>(só status HTTP, avisos, próprio resultado)" --> S
    A -- "ObservacaoDefensor<br/>(só telemetria agregada)" --> P
    O --> E
```

**Ciclo de cada rodada** (`flashsale/orquestrador.py`):

1. **Ação:** Scalper e Plataforma aplicam as decisões tomadas no fim da rodada anterior. As escolhas são **simultâneas**, como no jogo 2x2 do T1: nenhum lado vê a escolha do outro.
2. **Resposta:** o ambiente executa o checkout e devolve um status HTTP por requisição (200/202/302/401/403/409/429).
3. **Observação:** cada lado recebe **somente a sua observação parcial**. O Scalper não vê o modo de defesa e a Plataforma não sabe quem é bot.
4. **Adaptação:** cada lado decide a próxima rodada **a partir do que observou**.

**Como cada agente decide** (híbrido Agno + regras):

| Modo | Como a decisão é tomada |
| :--- | :--- |
| `--modo regras` (padrão) | As regras de decisão explícitas de cada agente decidem: crenças e lucro esperado no Scalper, escore de ameaça na Plataforma. É determinístico por seed e não precisa de chave de API. |
| `--modo llm` | Cada agente ganha um `Agent` do [Agno](https://docs.agno.com) (modelo Groq), com as instruções e *tools* do próprio agente e `output_schema` estruturado. **A proposta do LLM passa pelos guardrails do agente** (abaixo): se for bloqueada ou a chamada falhar, vale a decisão das regras (`fonte = llm->fallback`). O relatório compara, lado a lado, a proposta do LLM e a recomendação das regras. |

**Mecanismos de controle (guardrails)** — `flashsale/guardrails.py`

Seguimos o princípio das aulas: travas **determinísticas**, implementadas como *hooks* do Agno, em vez de um LLM vigiando outro.

| Guardrail | Hook do Agno | O que barra | Por que importa neste jogo |
| :--- | :--- | :--- | :--- |
| **Regras do agente** | `post_hook` → `OutputCheckError` | Propostas do LLM que violam as regras explícitas do agente (`validar`): orçamento, intensidade máxima, saltos de defesa sem evidência… | Impede que o LLM "trapaceie" as restrições econômicas do próprio agente. |
| **Injeção de prompt** | `pre_hook` (`PromptInjectionGuardrail` do Agno + padrões em português) | Entradas com padrões de *prompt injection* (ex.: "ignore as instruções") | **Canal adversarial real:** o Scalper lê os *avisos públicos* da plataforma, ou seja, texto controlado pelo adversário entra no prompt dele. |

Todo bloqueio fica registrado em `eventos.jsonl` (`bloqueio_guardrail`, `proposta_bloqueada`), aparece no console (⛔) e vai para a tabela "LLM × regras" do relatório. Os guardrails têm testes offline em `tests/test_guardrails.py`.

**Por que não usamos `Team` nem `Workflow` do Agno:** o sistema já é multiagente, mas os agentes são **adversários**, não membros de uma equipe com um líder que divide tarefas. Pôr um "líder" coordenando atacante e defensor contrariaria o próprio problema, já que cada lado decide sozinho e com informação parcial. A coordenação das rodadas é feita por um orquestrador determinístico na aplicação, que cumpre o papel de um *workflow*: a ordem dos passos é fixa e os agentes decidem o conteúdo. As aulas trataram essa interação "externa ao Agno" como uma opção legítima e alertaram contra usar multiagente só por usar. Também não usamos RAG: os agentes não precisam consultar documentos, e o Groq não oferece embeddings.

**Organização do código:**

```
trabalho2/
├── flashsale/
│   ├── contratos.py      # tipos e protocolos compartilhados (o "acordo" entre os módulos)
│   ├── config.py         # preços, custos das táticas, custos/atrito das defesas
│   ├── orquestrador.py   # loop de rodadas
│   ├── llm.py            # integração Agno + Groq (Agent, output_schema, tools, fallback)
│   ├── guardrails.py     # mecanismos de controle: pre_hook (injeção) e post_hook (regras)
│   ├── evidencias.py     # eventos.jsonl + saída no console
│   ├── relatorio.py      # relatorio.md + evolucao.png
│   ├── __main__.py       # CLI
│   ├── ambiente/         # checkout, defesas e população
│   └── agentes/          # scalper.py, plataforma.py e stubs.py
├── tests/                # contratos, orquestrador e testes de aceite de cada módulo
├── resultados/           # execuções (as de referência ficam em resultados/exemplo/)
├── slides/               # apresentação Reveal.js + gerar_dados.py (dados do replay)
└── fontes/enunciado.md   # enunciado do Trabalho 2
```

## 3. Como executar

Requisitos: [uv](https://docs.astral.sh/uv/). Ele instala o Python 3.12 e as dependências.

```bash
cd trabalho2
uv sync

uv run python -m flashsale                             # 5 rodadas, regras explícitas, seed 42
uv run python -m flashsale --rodadas 12 --seed 42      # execução canônica (seção 6.1)
uv run python -m flashsale --rodadas 12 --experimentos # contrafactuais + comparacao.md (seção 6.2)
uv run pytest -q                                       # testes (110)
```

**Contrafactuais**, para mostrar que a adaptação depende do adversário:

```bash
uv run python -m flashsale --defensor-estatico fifo              # plataforma não reage
uv run python -m flashsale --defensor-estatico sorteio_identidade
uv run python -m flashsale --atacante-estatico flood_ip_unico    # scalper não reage
```

**Modo com agentes LLM (Agno + Groq):**

```bash
cp .env.example .env        # preencha GROQ_API_KEY (gratuita em console.groq.com)
uv run python -m flashsale --modo llm
```

No plano gratuito, o Groq limita requisições e tokens por minuto. Por isso o prompt leva só as últimas 3 rodadas, e o Agno tenta de novo, com espera crescente, quando a API recusa a chamada. Se o limite estourar mesmo assim, use `MODELO_LLM=groq:openai/gpt-oss-20b`.

O modelo padrão é `groq:openai/gpt-oss-120b` (no plano gratuito do Groq, os modelos de texto disponíveis são `openai/gpt-oss-120b` e `openai/gpt-oss-20b`; o Llama 3.3 virou Enterprise). Para trocar, use `MODELO_LLM` no `.env`; outros provedores do Agno funcionam no formato `provedor:id`. Para ver as chamadas do Agno em detalhe, use `AGNO_DEBUG=true`.

## 4. Evidências geradas

Cada execução cria `resultados/<data>_<rótulo>/` com:

| Arquivo | Conteúdo |
| :--- | :--- |
| `eventos.jsonl` | uma linha por etapa (`acao`, `resposta`, `observacao`, `adaptacao`, `proposta_llm`, `recomendacao_regras`), com justificativas e a origem de cada decisão |
| `relatorio.md` | a tabela **Ação → Resposta → Observável → Adaptação** por rodada (formato do T1 §3.3), as métricas e a comparação LLM × regras |
| `evolucao.png` | unidades humanos × bots, índice de justiça, economia do conflito e linha do tempo das escolhas |
| `resumo.json` | as métricas por rodada |

**Execuções de referência commitadas** em [`resultados/exemplo/`](resultados/exemplo/):

- `canonica/`: 12 rodadas, seed 42, regras;
- `experimentos/`: os contrafactuais e o `comparacao.md`;
- `llm/`: 6 rodadas com agentes Agno + Groq (`gpt-oss-120b`).

**Métricas:**
- **Índice de justiça:** % das unidades vendidas a clientes legítimos.
- **Atrito:** % de clientes legítimos bloqueados ou que desistiram.
- **Lucro do Scalper**.
- **Custo da defesa**.

## 5. Agentes em detalhe

### 5.1 Ambiente e mecânica do checkout
_(Rodrigo — `flashsale/ambiente/`)_

O ambiente simula o endpoint `POST /api/v1/checkout/orders` em três camadas: geração de tráfego (`populacao.py`), pipeline de defesas (`defesas.py`) e consolidação do checkout (`checkout.py`). A eficácia de cada combinação ataque × defesa emerge das propriedades das requisições e das regras do pipeline, sem tabelas pré-calculadas.

**População gerada por rodada (`populacao.py`):**

| Origem | Rede / IP | Conta e CPF | Chegada (ms) | JS / PoW | 2FA |
| :--- | :--- | :--- | :---: | :---: | :---: |
| Clientes legítimos (300) | Residencial único (~10% em CGNAT móvel) | 1 por CPF; ~10% contas novas (< 7 dias) | 2000–5000 | ✔ (~90%) | ~95% |
| `flood_ip_unico` | 1 IP de datacenter (`45.10.0.1`) | Reutiliza ~20 contas novas | 5–300 | ✘ (0%) | ✘ |
| `proxies_distribuidos` | IPs residenciais distintos | Contas novas (0–3 dias), 1 por proxy | 10–500 | ✘ (0%) | ✘ |
| `navegador_headless` | IPs residenciais distintos | Contas novas (0–5 dias) | 300–1500 | ✔ (~85%) | ✘ |
| `identidades_reais` | Residencial/móvel distintos | Contas antigas de terceiros (100–1500 dias) | 1500–4000 | ✔ (~90%) | ✔ |

**Modos de defesa e respostas HTTP (`defesas.py`):**
- **`fifo`:** ordena por `chegada_ms` e vende até esgotar o estoque (`200` / `409`). Explora a quebra do pressuposto de **latência justa** (T1 §3.1): bots chegam em 5–300 ms enquanto humanos levam 2000–5000 ms.
- **`rate_limit_ip`:** conta requisições por IP e devolve `429` com `Retry-After` acima do limite (padrão 5). Contém o flood de IP único, mas gera falsos positivos em humanos atrás de CGNAT móvel e é contornado por `proxies_distribuidos`.
- **`fila_pow_token`:** redireciona quem não executa JS para a sala de espera (`302`), exige desafio PoW (`403` se falhar) e atribui posição aleatória na fila aos aprovados, anulando a vantagem de velocidade de rede. Scripts sem JS caem na fila; navegadores *headless* passam pelo desafio.
- **`sorteio_identidade`:** aplica janela de inscrição com 1 unidade por CPF (`403` em duplicatas), exige 2FA (`401` sem 2FA) e sorteia o estoque sem reposição com peso reduzido (`0,2`) para contas novas (< 7 dias), devolvendo `200` aos contemplados e `202` aos demais. Anuncia as regras em `avisos_publicos` e neutraliza *headless*, mas `identidades_reais` ainda furam o filtro por atenderem aos requisitos legítimos (quebra do pressuposto de **identidade única** do T1 §3.1 — risco residual).

**Observabilidade parcial (`checkout.py`):** antes do pipeline, humanos desistem conforme o atrito do modo (`prob_desistencia_humano`). Ao final, o Scalper recebe apenas as respostas dos próprios bots e os avisos públicos (`ObservacaoAtacante`), enquanto a Plataforma recebe apenas telemetria agregada de todo o tráfego (`ObservacaoDefensor`), sem acesso a `eh_bot`.

### 5.2 Agente Scalper
_(Artur — `flashsale/agentes/scalper.py`)_

O Scalper só vê as respostas das próprias requisições (`ObservacaoAtacante`): contagem por status HTTP, `Retry-After`, redirecionamento à fila, avisos públicos, unidades obtidas, custo e receita. Ele nunca lê o modo de defesa nem a configuração do servidor. Ele infere a defesa a partir desses sinais e escolhe a tática de maior lucro esperado.

**Crenças (memória de eficácia).** Para cada tática, o Scalper guarda quantas unidades espera obter. Os valores iniciais são otimistas para as táticas baratas (flood 90, proxies 70, headless 50, identidades reais 20), porque, sem informação, o checkout pode ser um FIFO, em que a velocidade vence (A1 do T1). Depois de usar uma tática, a crença dela é atualizada por média móvel exponencial:

`crença ← 0,6 · unidades_obtidas + 0,4 · crença`

**Inferência da defesa (`inferir_defesa`).** O 403 é ambíguo: na fila significa falha no desafio PoW e no sorteio significa CPF já inscrito. Um flood contra o sorteio com 20 CPFs recebe 1.980×403 e 20×401, e uma regra do tipo "muito 403 → fila" erraria. Por isso a inferência segue uma prioridade:

| Prioridade | Sinal observado | Hipótese | Táticas penalizadas | Nova tática típica |
| :---: | :--- | :--- | :--- | :--- |
| 1 | Aviso "sala de espera ativa com verificacao PoW" | Fila exige JS/token | flood, proxies | `navegador_headless` |
| 1 | Avisos "venda por sorteio", "2FA obrigatorio", "1 unidade por CPF" | Identidade verificada | flood, proxies, headless | `identidades_reais` ou `desistir` |
| 2 | 302 ou `redirecionado_para_fila` | Fila exige JS/token | flood, proxies | `navegador_headless` |
| 2 | 401 ou 202 | Identidade verificada | flood, proxies, headless | `identidades_reais` ou `desistir` |
| 3 | ≥ 20% de 429 ou `Retry-After` | Rate limit por IP | flood | `proxies_distribuidos` |
| 3 | ≥ 20% de 403 sem nenhum sinal acima | Fila (hipótese fraca) | flood, proxies | `navegador_headless` |
| — | Só 200/409 | FIFO | nenhuma | mantém a mais lucrativa (flood) |

Os avisos são comparados sem diferenciar maiúsculas e acentos. Quando a tática usada recebe só 200/409, mas é uma tática que a defesa suposta não pega (por exemplo, proxies sob rate limit), a hipótese anterior é **mantida**: a ausência de bloqueio não prova que a defesa sumiu. Se o próprio flood voltar a receber só 200/409, o Scalper conclui que a defesa relaxou.

**Lucro esperado e escolha.** A crença de uma tática penalizada pela hipótese é multiplicada por 0,1. Em seguida:

`lucro_esperado(t) = min(crença_efetiva, intensidade, estoque) × margem − custo_tatica(t, intensidade)`

Cada tática usa a intensidade padrão da `config.py`, reduzida se não couber no orçamento. O Scalper escolhe a tática de maior lucro esperado dentro de `orcamento_scalper_por_rodada`.

**Desistência e reavaliação.** Se o maior lucro esperado for ≤ 0, o Scalper escolhe `desistir` (custo zero), a decisão econômica do T1 §8. Desistir para sempre impediria notar que a defesa relaxou. Por isso, depois de 2 observações seguidas sem atacar, ele faz uma **sondagem** com a tática mais barata (flood, R$ 150). A regra depende do que foi observado, não do número da rodada.

**Justificativas.** Cada decisão cita o sinal que sustenta a hipótese (por exemplo, *"1995 de 2000 respostas 429 com Retry-After → hipótese rate_limit_ip"*), a crença, o custo e o lucro esperado da tática escolhida e da melhor alternativa. Assim elas aparecem no relatório e no console.

**Guardrail de saída (`validar`).** Vira o `post_hook` do Agent Agno do Scalper e rejeita propostas do LLM que:
- custem mais que o orçamento por rodada;
- passem da `intensidade_maxima` da tática;
- sejam incoerentes: atacar com intensidade 0 ou desistir com intensidade > 0.

**Interface com o LLM.**
- `instrucoes_llm()`: descreve o objetivo, as táticas e seus custos, o significado de cada sinal (na ordem de prioridade acima), as restrições e o alerta de que avisos públicos são texto do adversário.
- `contexto_llm()`: traz as crenças e o lucro esperado de cada tática, a hipótese ativa com o sinal, o orçamento e a última observação. Na fila e no sorteio, `tempo_esgotamento_ms` aparece como "N/A (alocação não depende da ordem de chegada)".
- `estimar_lucro(tatica)`: a *tool* que devolve a crença, a penalização, a intensidade, o custo e o lucro esperado de uma tática.

### 5.3 Agente Plataforma
_(Gabriel — `flashsale/agentes/plataforma.py`)_

A Plataforma usa a telemetria agregada de `ObservacaoDefensor` e começa em FIFO.
O escore de ameaça é uma soma ponderada de seis componentes entre 0 e 1.

| Componente | Peso |
| --- | ---: |
| Fração de requisições do IP mais ativo | 15% |
| Fração de requisições de datacenter | 15% |
| Fração de requisições de contas novas | 15% |
| Compartilhamento por IP, de 0 para uma conta até 1 para dez ou mais | 10% |
| Fração de vendas suspeitas, zero quando não há vendas | 30% |
| Fração de respostas que indicam intervenção do modo aplicado | 15% |

A fração de intervenções usa o total de requisições como denominador. O
rate limit conta HTTP 429. A fila conta HTTP 302 (redirecionamento) e 403
(falha de desafio ou token). O sorteio conta HTTP 401 (falha de 2FA) e
403 (inscrição duplicada).

O escore total e o subtotal ponderado dos quatro componentes de perfil do
tráfego resumem os sinais para inspeção. A política classifica a ameaça pelos
limiares das vendas suspeitas e das intervenções, com prioridade para a fração
de vendas suspeitas. O perfil do tráfego ajuda a escolher o modo ao escalar.

- **Ameaça ativa.** A partir de 35% de vendas suspeitas, a Plataforma sobe pelo
  menos um nível, até o sorteio. Tráfego concentrado (IP mais ativo com pelo
  menos 10% ou datacenter com pelo menos 20%) recebe rate limit se o modo
  aplicado for FIFO. Com concentração abaixo desses limiares e pelo menos
  25% de contas novas, pode passar direto de FIFO para a fila. Na fila,
  uma ameaça ativa sempre leva ao sorteio. Sucesso no desafio a partir de 50%
  reforça apenas a hipótese registrada de que o tráfego suspeito está passando.
- **Ameaça contida.** Abaixo de 35% de vendas suspeitas, mantém o modo se as
  intervenções chegarem a 15% das requisições.
- **Sem ameaça.** Nos demais casos, reduz um nível após duas observações
  normais consecutivas sob o mesmo modo. Uma ameaça ou mudança de modo reinicia
  a contagem. Em FIFO, poucas vendas suspeitas mantêm o checkout direto,
  mesmo quando o perfil do tráfego eleva o escore.

O limiar de 35% foi calibrado acima da taxa observada no cenário legítimo
deste simulador. No checkout do PR #2 (`4d47630`), contas novas e IPs
compartilhados podem marcar vendas legítimas como suspeitas. Sem bots
(`DESISTIR`, intensidade zero), com a configuração padrão de demanda e as
seeds de 0 a 99, a primeira rodada teve média de 18,80% e máximo de 26%.
Ao longo de oito rodadas por seed, a média foi de 19,11% e o máximo foi de
31% (seed 99, rodada 3). A Plataforma manteve FIFO nas 800 rodadas.

A justificativa estima a utilidade observada como
`justiça − peso_atrito × atrito − custo_normalizado`. A justiça estimada é o
complemento da fração de vendas suspeitas, o atrito estimado é a razão entre
reclamações e requisições e o custo observado é normalizado pelo maior custo
de defesa configurado. A decisão também informa o custo configurado e a
desistência prevista para o modo recomendado, para explicitar o que se ganha
em proteção e o que se paga em atrito e custo.

No relatório, o atrito é a soma de participantes humanos bloqueados e desistentes
dividida pelo total de humanos participantes. O simulador dispõe desses rótulos
para medir o resultado. A Plataforma vê reclamações agregadas, que também podem
refletir frustração com o estoque esgotado.

O LLM recebe a telemetria, a contagem de observações normais e os perfis
configurados. A ferramenta `avaliar_ameaca()` expõe o escore, seus componentes,
o subtotal do perfil de tráfego, o estado e o modo recomendado. No guardrail
de saída, `validar()` só aceita o modo recomendado pelas regras, com o
parâmetro padrão ou zero para delegar ao padrão. Uma proposta de outro modo é
rejeitada e pode aparecer no relatório. A decisão aplicada no fallback segue
as regras.

## 6. Resultados e análise

Todos os números abaixo vêm das execuções commitadas em [`resultados/exemplo/`](resultados/exemplo/) (modo `regras`, seed 42) e são reproduzíveis com os comandos da seção 3.

### 6.1 Execução canônica
_(Fade — `uv run python -m flashsale --rodadas 12 --seed 42` → [`resultados/exemplo/canonica/`](resultados/exemplo/canonica/relatorio.md))_

| Rodada | Scalper | Plataforma | Un. bots | Justiça | O que foi observado e provocou a adaptação seguinte |
| :---: | :--- | :--- | ---: | ---: | :--- |
| 1 | flood (IP único) | FIFO | 100 | 0% | **Plataforma:** 87% do tráfego vem de um IP de datacenter e 100% das vendas são suspeitas, então escala para *rate limit* |
| 2 | flood | rate limit | 5 | 95% | **Scalper:** recebe 1.995 respostas 429 com `Retry-After` de 2.000, forma a hipótese de bloqueio por IP e troca para proxies |
| 3 | proxies | rate limit | 100 | 0% | **Plataforma:** as vendas continuam 100% suspeitas, mas o IP mais ativo tem só 2% do tráfego (ataque distribuído), então passa para fila + PoW |
| 4 | proxies | fila + PoW | 0 | 100% | **Scalper:** recebe 300 respostas 302 e o aviso "sala de espera com PoW", conclui que a fila exige JS e passa a usar navegador *headless* |
| 5 | headless | fila + PoW | 34 | 66% | **Plataforma:** 52% das vendas são suspeitas mesmo com a fila, então escala para sorteio + 2FA |
| 6 | headless | sorteio | 0 | 100% | **Scalper:** recebe 401 e os avisos de sorteio, 2FA e 1 unidade por CPF; só restam as identidades reais |
| 7 | identidades reais | sorteio | 24 | 76% | **Plataforma:** só 4% das vendas são suspeitas; é a 1ª observação normal |
| 8 | identidades reais | sorteio | 16 | 84% | **Plataforma:** 2ª observação normal seguida; **reduz para a fila** para cortar custo e atrito |
| 9 | identidades reais | fila + PoW | 20 | 80% | **Scalper:** o aviso de sorteio some e volta o de PoW; ele **volta ao headless**, que é mais barato |
| 10 | headless | fila + PoW | 28 | 72% | **Plataforma:** as vendas suspeitas sobem a 38%, com 42% de contas novas, e ela **volta ao sorteio** |
| 11 | headless | sorteio | 0 | 100% | **Scalper:** os avisos de sorteio voltam e ele retorna às identidades reais |
| 12 | identidades reais | sorteio | 20 | 80% | — |

![Evolução da execução canônica](resultados/exemplo/canonica/evolucao.png)

**Leitura.** As rodadas 1 a 6 reproduzem, agora em código, a corrida armamentista desenhada no T1 §3.3 (rate limit → fila/PoW → sorteio/identidade). Ninguém programou essa sequência: cada passo decorre do que o lado oposto observou. Como as jogadas são simultâneas, cada lado reage à jogada **anterior** do outro. É por isso que, por exemplo, o flood ainda acontece na rodada 2, já sob rate limit.

As rodadas 7 a 12 mostram algo que o T1 só previa. Quando a ameaça some, a Plataforma relaxa a defesa para reduzir custo e atrito. O Scalper, que lê os avisos públicos, percebe a mudança na mesma hora e volta a uma tática mais barata. A interação **não converge para um ponto fixo**: ela oscila entre fila e sorteio, e as identidades reais seguem levando de 16 a 24 unidades por rodada (o risco residual).

### 6.2 Contrafactuais
_(Fade — `uv run python -m flashsale --rodadas 12 --experimentos` → [`resultados/exemplo/experimentos/comparacao.md`](resultados/exemplo/experimentos/comparacao.md))_

Para provar que a adaptação é real, desligamos a adaptação de um dos lados e observamos o que muda no outro, mantendo a mesma seed e o mesmo código.

| Cenário (12 rodadas) | Scalper | Plataforma | Un. bots | Justiça média | Lucro Scalper (R$) | Custo defesa (R$) |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: |
| **Ambos adaptativos** | flood ×2 → proxies ×2 → headless ×2 → identidades ×3 → headless ×2 → identidades | fifo → RL ×2 → fila ×2 → sorteio ×3 → fila ×2 → sorteio ×2 | 347 | 71% | 187.600 | 43.000 |
| Ambos adaptativos, seed 43 | idem até a rodada 11; na 12ª **sonda com flood** | idem | 324 | 73% | 180.850 | 43.000 |
| Plataforma fixa em FIFO | flood ×12 | fifo ×12 | 1.200 | 0% | 838.200 | 0 |
| Plataforma fixa em sorteio | flood → identidades ×9 → proxies → identidades | sorteio ×12 | 204 | 83% | 46.150 | 72.000 |
| Scalper fixo em flood | flood ×12 | fifo → RL ×11 | 155 | 87% | 106.700 | 5.500 |

- **Sem defesa que reage, o Scalper nunca muda.** Contra o FIFO fixo, o flood nunca é bloqueado e ele o repete 12 vezes. A mudança de tática na execução canônica, portanto, não vem de um roteiro nem do número da rodada: vem da resposta do defensor.
- **O caminho do Scalper depende do que ele encontra.** Contra o sorteio fixo, ele pula proxies e headless e vai direto para as identidades reais, porque os avisos de sorteio penalizam todas as táticas automatizadas de uma vez.
- **Sem atacante que se adapta, a Plataforma não escala.** Contra um flood fixo, o rate limit basta e ela para nele: custo de R$ 5.500, contra R$ 43.000 no cenário adaptativo. Ela também não reduz a defesa, porque os 429 mostram que o rate limit continua trabalhando. A escalada até a fila e o sorteio é causada pela adaptação do atacante.
- **Defesa máxima fixa protege, mas custa caro.** O sorteio fixo dá a maior justiça entre os cenários com defesa forte (83%), com o maior custo (R$ 72.000) e o maior atrito (cerca de 20% dos humanos prejudicados em todas as rodadas). A Plataforma adaptativa troca 12 pontos de justiça por 40% menos custo e por rodadas de atrito baixo.

**Matriz tática × defesa do ambiente** (unidades obtidas pelos bots em uma rodada, média de 30 seeds; gerada por `slides/gerar_dados.py`):

| Tática ↓ / Defesa → | FIFO | Rate limit | Fila + PoW | Sorteio + 2FA |
| :--- | ---: | ---: | ---: | ---: |
| flood (IP único) | **100** | 5 | 0 | 0 |
| proxies distribuídos | **100** | **100** | 0 | 0 |
| navegador headless | **100** | **100** | 34 | 0 |
| identidades reais | 30 | 30 | 18 | 22 |
| *atrito para humanos* | *0%* | *5%* | *18%* | *20%* |

Cada defesa neutraliza a tática anterior, mas não a seguinte. É essa "escada", que emerge da mecânica do ambiente (seção 5.1), que torna a adaptação vantajosa para os dois lados.

### 6.3 Execução com LLM (Agno + Groq)
_(Fade — `uv run python -m flashsale --modo llm --rodadas 6` → [`resultados/exemplo/llm/`](resultados/exemplo/llm/relatorio.md))_

Nas 6 rodadas, os dois agentes LLM fizeram 14 propostas, todas aceitas pelos guardrails. Os agentes chamaram as próprias *tools* (`estimar_lucro` e `avaliar_ameaca`) em 12 das 14 decisões, e todas as propostas coincidiram com a recomendação das regras. A trajetória é a mesma das 6 primeiras rodadas da execução canônica. Isso indica que, com o contexto e as *tools* que cada agente fornece, o LLM chega à mesma melhor resposta das regras e acrescenta uma justificativa em linguagem natural. Os casos de bloqueio (proposta que viola as regras do agente e injeção de prompt nos avisos públicos) são exercitados em `tests/test_guardrails.py`, sem depender da API.

### 6.4 Análise por integrante

#### Ambiente (Rodrigo Thoma da Silva)

A matriz acima não foi digitada: ela sai das propriedades das requisições geradas em `populacao.py` e das regras de `defesas.py`. O flood perde para o rate limit porque concentra 2.000 requisições em um IP. Os proxies passam pelo rate limit porque usam um IP por requisição, mas caem na fila porque não executam JS. O headless resolve o PoW (cerca de 85% de sucesso), mas recebe uma posição aleatória na fila, o que explica as cerca de 34 unidades em vez de 100. Ele cai no sorteio porque usa contas novas sem 2FA.

As identidades reais são o único caso que nenhuma defesa zera: contas antigas, com 2FA e CPFs distintos, são indistinguíveis de clientes legítimos pelas regras do checkout. Isso materializa a quebra do pressuposto de identidade única do T1 §3.1. O custo dessas defesas recai sobre os humanos: o atrito sobe de 0% (FIFO) para cerca de 20% (sorteio), por desistência, CGNAT no rate limit e falha no desafio. A observabilidade parcial também tem consequência adversarial: os avisos públicos que a plataforma precisa exibir aos clientes (fila, sorteio, 2FA) são exatamente o sinal que o Scalper usa para inferir a defesa.

#### Scalper (Artur Wahlbrink Kraemer)

Números da execução canônica (`resultados/exemplo/canonica/`, rodadas 1 a 7):

1. **R1–R2, flood:** sem informação, o flood é a tática de maior lucro esperado (90 un. × R$ 700 − R$ 150 = R$ 62.850). Contra o FIFO, ele levou as 100 unidades (lucro de R$ 69.850) e a crença subiu para 96.
2. **R3, proxies:** o flood recebeu 1.995×429 com `Retry-After` e levou só 5 unidades. A hipótese passou a ser rate limit, o flood foi penalizado e os proxies venceram (R$ 47.500 esperados). Os proxies levaram as 100 unidades: o limite por IP não segura tráfego distribuído.
3. **R4, proxies de novo:** sem bloqueio. Como os proxies contornam o rate limit, a hipótese foi mantida, e a crença dos proxies subiu para 88.
4. **R5, headless:** a Plataforma passou à fila, e os proxies receberam 300×302 com o aviso de PoW (0 unidades). Flood e proxies foram penalizados, e o headless venceu (R$ 31.500 esperados). Ele obteve 34 unidades, já que a posição aleatória na fila anula a velocidade.
5. **R7, identidades reais:** contra o sorteio, o headless recebeu 150×401 com os avisos de sorteio e 2FA. Só restaram as identidades reais (R$ 4.500 esperados), que obtiveram 24 unidades: o risco residual do T1 §3.4.

Cada escalada da Plataforma reduziu o lucro do Scalper, de R$ 69.850 em R1 para R$ 7.300 em R7, e o empurrou para táticas mais caras. Essa é a resposta à pergunta central do lado do atacante. Com margem menor, ou com crença das identidades abaixo de 13,6 un., o lucro esperado ficaria ≤ 0 e o Scalper desistiria.

Nas rodadas 8 a 12, a inferência por avisos mostra o outro lado da moeda: quando o aviso de sorteio sumiu (R9), o Scalper concluiu que a defesa havia relaxado e voltou ao headless, que custa R$ 3.500 contra R$ 9.500 das identidades. Com isso, o lucro subiu de R$ 1.700 (R8) para R$ 16.100 (R10).

#### Plataforma (Gabriel Camargo Ortiz)

A Plataforma reage ao que a telemetria mostra, não à tática em si, que ela não vê. Na rodada 1, o tráfego concentrado (87% no IP mais ativo, 87% de datacenter) e 100% de vendas suspeitas levam ao rate limit, a resposta mais barata para esse perfil (R$ 500, 1% de desistência). Na rodada 3, as vendas continuam 100% suspeitas, mas o tráfego está disperso (top IP com 2%). O limiar de vendas suspeitas indica ameaça ativa sob o rate limit, e a regra de escalada sobe um nível, para a fila. Na rodada 5, a fila já não basta (52% de vendas suspeitas) e ela vai ao sorteio.

A regra de redução (dois sinais normais seguidos) é o que faz a interação continuar depois da rodada 7. Ela evita manter o modo mais caro (R$ 6.000 e cerca de 15% de desistência por rodada) quando a ameaça parece contida. Na rodada 8, porém, a Plataforma só via 13% de vendas suspeitas: as identidades reais são parecidas demais com clientes legítimos para serem notadas. Ao reduzir para a fila, ela abriu espaço para o headless, e precisou de mais uma rodada (R10, 38% de vendas suspeitas) para detectar a volta da ameaça e escalar de novo.

O contrafactual "Scalper fixo em flood" mostra o outro extremo: com ameaça contida e 429 visíveis, ela fica no rate limit por 11 rodadas, sem gastar com defesas que não seriam necessárias. O custo total da defesa adaptativa (R$ 43.000) foi 40% menor que o do sorteio fixo (R$ 72.000), ao preço de 12 pontos de justiça média.

### 6.5 Resposta à pergunta central
_(grupo)_

> *Como as decisões de um agente influenciam o comportamento do adversário nas rodadas seguintes?*

1. **Por meio do que o outro lado passa a observar.** Nenhum agente vê a decisão do outro. A Plataforma vê concentração de IP, contas novas e vendas suspeitas. O Scalper vê status HTTP e avisos públicos. Cada decisão altera esses sinais, e os sinais alterados mudam a melhor resposta do adversário na rodada seguinte. O atraso de uma rodada (seção 6.1) é a assinatura dessa dependência.
2. **A dependência é causal, não coincidência.** Nos contrafactuais (seção 6.2), quando um lado deixa de reagir, o outro também para de mudar: o Scalper fica no flood contra o FIFO, e a Plataforma fica no rate limit contra o flood.
3. **A defesa não "vence": ela muda a economia do ataque.** Cada escalada empurrou o Scalper para táticas mais caras e menos rentáveis: de cerca de R$ 70 mil por rodada para R$ 2 mil a R$ 16 mil. Em contrapartida, aumentou o custo e o atrito da Plataforma. O ponto de parada do conflito é econômico, como concluiu o T1 §8: o Scalper desiste quando o lucro esperado fica ≤ 0, e a Plataforma relaxa quando a defesa custa mais do que protege.
4. **Relaxar a defesa convida o retorno do ataque.** Os avisos públicos que a Plataforma precisa exibir vazam o modo de defesa. Quando ela reduz o nível para cortar custo, o Scalper percebe na rodada seguinte e volta a uma tática mais barata. O resultado é uma oscilação persistente, e não um equilíbrio estável.

## 7. Limitações, risco residual e melhorias

O checkout simula a alocação de estoque por rodada e representa fila, desafios
e 2FA por regras e probabilidades configuradas. Os custos operacionais e as
taxas de desistência são ilustrativos. A disponibilidade da API sob carga, a
latência real, o serviço de contas e a retenção de carrinho ficam fora desse
recorte. A situação A3 da análise do T1, em que reservas sem pagamento retêm
estoque, exige um cenário próprio. [T1, §3.4 — Ameaças e Riscos](../trabalho1/README.md#34-ameaças-e-riscos)

A defesa reduz a vantagem da velocidade explorada em A1, mas a telemetria
agregada confunde demanda legítima com padrões suspeitos. Um IP compartilhado
pode agrupar clientes legítimos, enquanto contas antigas e tráfego residencial
podem parecer normais. O limite de uma unidade por CPF e o 2FA reduzem o efeito
da multiplicação de contas descrita em A2. Ainda há risco quando várias
identidades reais distintas passam pelas verificações. O modo mais restritivo
também pode aumentar falsos positivos e desistências. [T1, §3.4.4 — Risco Residual](../trabalho1/README.md#risco-residual)

Sob tráfego intenso, o denominador de `reclamacoes / total_requisicoes`
pode diluir o atrito estimado pela Plataforma. Bots também podem operar fora
de datacenters, de modo que contar requisições desse recorte não equivale a
contar clientes legítimos.

Uma próxima etapa é repetir a execução integrada por mais rodadas, com várias
sementes e perfis de demanda, e comparar justiça, atrito e custo com os modos
fixos. Uma API de teste permitiria medir latência, disponibilidade e abandono
sob carga. Com mais dados, a política de limiares serviria de referência para
avaliar aprendizado por reforço usando essas mesmas métricas.

**Limitações do núcleo e da integração (Fade):**

- No modo `llm`, o guardrail de saída da Plataforma só aceita o modo recomendado pelas regras. Na prática, o LLM da Plataforma explica a decisão, mas não tem autonomia para divergir. No Scalper, o guardrail barra apenas violações de orçamento e coerência, e o LLM pode escolher outra tática.
- O Scalper penaliza as táticas descartadas pela hipótese multiplicando a crença por 0,1, e não zerando-a. Com crenças antigas altas, uma tática barata e "penalizada" ainda pode vencer as identidades reais. É o que acontece na rodada 12 da seed 43, quando ele sonda com flood sob sorteio.
- Na fila, o denominador de `taxa_sucesso_desafio` inclui requisições que não executam JS e por isso nem chegaram ao desafio.
- O modo `llm` depende do limite do plano gratuito do Groq (cerca de 30 requisições e 8.000 tokens por minuto). Execuções longas ficam lentas por causa das novas tentativas com espera.

## 8. Contribuições individuais

O histórico de commits de cada integrante pode ser conferido com `git log --author=<nome> -- trabalho2/`. Os módulos foram integrados por *pull requests* na branch `dev`.

| Integrante | Responsabilidade | Código | Testes / validação | Seções deste README | Vídeo (slides) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Fade Hassan Husein Kanaan** | Núcleo e integração: contratos entre os módulos, orquestrador das rodadas, agentes Agno + Groq, guardrails, evidências, relatório e CLI com contrafactuais | `flashsale/{contratos,config,orquestrador,llm,guardrails,evidencias,relatorio,fabrica,__main__}.py`, `agentes/stubs.py` | testes de contrato, do orquestrador, dos guardrails e de aceite dos módulos | 2, 3, 4, 6.1, 6.2, 6.3 e 6.5 | Arquitetura, demonstração no terminal e replay da execução, LLM com guardrails (slides 4 a 6) · [1:57](https://www.youtube.com/watch?v=e4fkzkbcbrU&t=117s) |
| **Rodrigo Thoma da Silva** | Ambiente: checkout simulado, população de humanos e bots, pipeline dos 4 modos de defesa, observações parciais e métricas de justiça e atrito | `flashsale/ambiente/{populacao,defesas,checkout}.py` | aceite do ambiente (`test_aceite_ambiente.py`); RNG por rodada e tempo de esgotamento corrigidos | 1, 5.1 e 6.4 (Ambiente) | Abertura, escopo e mecânica do ambiente (slides 1 a 3) · [0:00](https://www.youtube.com/watch?v=e4fkzkbcbrU&t=0s) |
| **Artur Wahlbrink Kraemer** | Agente Scalper: crenças com EMA, inferência da defesa por sinais, lucro esperado, desistência e sondagem, *tool* `estimar_lucro` e guardrail de saída | `flashsale/agentes/scalper.py` | `test_scalper_inferencia.py`, `test_scalper_regras.py`, `test_tempo_esgotamento_none.py` | 5.2 e 6.4 (Scalper) | Agente Scalper, contrafactuais e pergunta central (slides 7 e 8) · [5:52](https://www.youtube.com/watch?v=e4fkzkbcbrU&t=352s) |
| **Gabriel Camargo Ortiz** | Agente Plataforma: escore de ameaça, escalada e redução, utilidade justiça × atrito × custo, *tool* `avaliar_ameaca` e guardrail de saída | `flashsale/agentes/plataforma.py` | `test_aceite_plataforma.py` (incluindo o teste de tráfego legítimo) e a calibração do limiar com 100 seeds | 5.3, 6.4 (Plataforma) e 7 | Agente Plataforma, limitações e encerramento (slides 9 a 11) · [7:35](https://www.youtube.com/watch?v=e4fkzkbcbrU&t=455s) |

## 9. Declaração de uso de IA generativa

Durante o desenvolvimento deste trabalho, o grupo utilizou ferramentas de IA generativa como apoio, entre elas **Claude (Claude Code)**, **ChatGPT** e **Codex CLI**. O uso foi feito por todos os integrantes, cada um no seu módulo.

### 9.1 Tarefas em que a IA generativa foi utilizada

- apoio na implementação e revisão do código Python (núcleo, ambiente e agentes) e na escrita de testes;
- consulta à documentação do Agno e do Groq, e diagnóstico de erros de integração (por exemplo, a incompatibilidade entre JSON mode e *tool calling* no Groq);
- organização e revisão do texto deste README e da análise dos resultados;
- elaboração dos slides e do roteiro da apresentação.

> **Atenção à diferença:** o LLM usado **em tempo de execução** pelos agentes (`--modo llm`, Agno + Groq) faz parte do sistema implementado e está descrito na seção 2. Esta declaração trata do uso de IA **no desenvolvimento** do trabalho.

### 9.2 Metodologia de verificação e validação

O que foi produzido com auxílio de IA foi revisado pelo grupo antes de entrar no repositório. A verificação incluiu:

- **Testes automatizados:** 110 testes (`uv run pytest`), entre testes de contrato, de aceite de cada módulo e de integração. Eles verificam, por exemplo, que nunca há venda acima do estoque e que o Scalper nunca recebe informação que só a simulação conhece.
- **Revisão por *pull request*:** cada módulo foi integrado à `dev` por PR, com conferência dos contratos de `contratos.py` e dos critérios de aceite.
- **Contrafactuais:** a bateria `--experimentos` confirma que as adaptações dependem do adversário e não de um roteiro (seção 6.2).
- **Conferência dos números:** os valores citados neste README foram conferidos com os arquivos de `resultados/exemplo/`.
- **Domínio do conteúdo:** cada integrante revisou as regras e as justificativas do próprio módulo, para conseguir explicá-las no vídeo.

A IA foi uma ferramenta de apoio. A responsabilidade pelas decisões de projeto, pela validação técnica e pelo conteúdo apresentado é dos integrantes do grupo, no mesmo critério adotado no [T1 — Declaração sobre Uso de IA Generativa](../trabalho1/README.md#6-declaração-sobre-uso-de-ia-generativa).
