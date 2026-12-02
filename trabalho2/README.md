<div align="center">

# Flash Sale × Scalper Bots
### Trabalho 2 — Implementação de um Sistema Adversarial com Agentes

<p align="center">
  <b>Engenharia de Software Adversarial</b><br>
  <i>Protótipo funcional do sistema modelado no <a href="../README.md">Trabalho 1</a></i>
</p>

</div>

> **Pergunta central:** *Como as decisões de um agente influenciam o comportamento do adversário nas rodadas seguintes?*

> 📋 **Divisão do trabalho entre os integrantes:** [TAREFAS.md](TAREFAS.md)  
> 🎥 **Vídeo:** _(link após a gravação)_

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
└── resultados/           # execuções (a canônica fica em resultados/exemplo/)
```

## 3. Como executar

Requisitos: [uv](https://docs.astral.sh/uv/). Ele instala o Python 3.12 e as dependências.

```bash
cd trabalho2
uv sync

uv run python -m flashsale                       # 5 rodadas, regras explícitas, seed 42
uv run python -m flashsale --rodadas 8 --seed 7  # outra configuração
uv run python -m flashsale --experimentos        # contrafactuais + comparacao.md
uv run pytest -q                                 # testes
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

### 6.1 Execução canônica
_(Fade — após a integração: tabela por rodada e gráfico de `resultados/exemplo/`)_

### 6.2 Contrafactuais
_(Fade — `comparacao.md` da bateria `--experimentos`)_

### 6.3 Análise por integrante
_(cada integrante escreve e assina a sua subseção)_

_Plataforma (Gabriel Camargo Ortiz) — análise pendente da execução com o checkout e o Scalper integrados._

> **RASCUNHO — Scalper (Artur Wahlbrink Kraemer).** Texto preliminar, a revisar depois da execução canônica em `resultados/exemplo/`. Números da execução local `--rodadas 7 --seed 42` (modo regras).
>
> 1. **R1–R2, flood:** sem informação, o flood é o de maior lucro esperado (90 un. × R$ 700 − R$ 150 = R$ 62.850). Contra o FIFO ele levou as 100 unidades (lucro de R$ 69.850) e a crença subiu para 96.
> 2. **R3, proxies:** o flood recebeu 1.995×429 com `Retry-After` (5 unidades). A hipótese passou a ser rate limit, o flood foi penalizado e os proxies venceram (R$ 47.500 esperados). Os proxies levaram as 100 unidades: o limite por IP não segura tráfego distribuído.
> 3. **R4, proxies de novo:** sem bloqueio, mas os proxies contornam o rate limit, então a hipótese foi mantida e a crença dos proxies subiu para 88.
> 4. **R5, headless:** a Plataforma passou à fila e os proxies receberam 300×302 com o aviso de PoW (0 unidades). Flood e proxies foram penalizados e o headless venceu (R$ 31.500 esperados). Ele obteve 34 unidades, já que a posição aleatória na fila anula a velocidade.
> 5. **R7, identidades reais:** contra o sorteio, o headless recebeu 150×401 com os avisos de sorteio/2FA. Só restaram as identidades reais (R$ 4.500 esperados), que obtiveram 24 unidades: o risco residual do T1 §3.4.
>
> Cada escalada da Plataforma reduziu o lucro do Scalper (de R$ 69.850 em R1 para R$ 7.300 em R7) e o empurrou para táticas mais caras, que é a resposta à pergunta central do lado do atacante. Com margem menor ou crença das identidades abaixo de 13,6 un., o lucro esperado ficaria ≤ 0 e o Scalper desistiria.

### 6.4 Resposta à pergunta central
_(grupo)_

## 7. Limitações, risco residual e melhorias

O checkout simula a alocação de estoque por rodada e representa fila, desafios
e 2FA por regras e probabilidades configuradas. Os custos operacionais e as
taxas de desistência são ilustrativos. A disponibilidade da API sob carga, a
latência real, o serviço de contas e a retenção de carrinho ficam fora desse
recorte. A situação A3 da análise do T1, em que reservas sem pagamento retêm
estoque, exige um cenário próprio. [T1, §3.4 — Ameaças e Riscos](../README.md#34-ameaças-e-riscos)

A defesa reduz a vantagem da velocidade explorada em A1, mas a telemetria
agregada confunde demanda legítima com padrões suspeitos. Um IP compartilhado
pode agrupar clientes legítimos, enquanto contas antigas e tráfego residencial
podem parecer normais. O limite de uma unidade por CPF e o 2FA reduzem o efeito
da multiplicação de contas descrita em A2. Ainda há risco quando várias
identidades reais distintas passam pelas verificações. O modo mais restritivo
também pode aumentar falsos positivos e desistências. [T1, §3.4.4 — Risco Residual](../README.md#risco-residual)

Sob tráfego intenso, o denominador de `reclamacoes / total_requisicoes`
pode diluir o atrito estimado pela Plataforma. Bots também podem operar fora
de datacenters, de modo que contar requisições desse recorte não equivale a
contar clientes legítimos.

Uma próxima etapa é repetir a execução integrada por mais rodadas, com várias
sementes e perfis de demanda, e comparar justiça, atrito e custo com os modos
fixos. Uma API de teste permitiria medir latência, disponibilidade e abandono
sob carga. Com mais dados, a política de limiares serviria de referência para
avaliar aprendizado por reforço usando essas mesmas métricas.

## 8. Contribuições individuais

| Integrante | Módulo | Arquivos principais |
| :--- | :--- | :--- |
| **Fade Hassan Husein Kanaan** | Núcleo: contratos, orquestrador, integração Agno/LLM, evidências, relatório, CLI, testes de contrato | `flashsale/{contratos,config,orquestrador,llm,evidencias,relatorio,__main__,fabrica}.py`, `agentes/stubs.py`, `tests/` |
| **Rodrigo Thoma da Silva** | Ambiente / checkout | `flashsale/ambiente/` |
| **Artur Wahlbrink Kraemer** | Agente Scalper | `flashsale/agentes/scalper.py` |
| **Gabriel Camargo Ortiz** | Agente Plataforma | `flashsale/agentes/plataforma.py` |

## 9. Declaração de uso de IA

Gabriel Camargo Ortiz usou o **Codex CLI** para implementar e revisar o Agente
Plataforma, atualizar a documentação, organizar os pontos da fala e executar
os testes de aceite e de contrato. A verificação incluiu a conferência do
código com `TAREFAS.md` e com os contratos, além da leitura do relatório do
pytest.
Esta declaração segue a estrutura de atividades e verificação do T1 e
registra o uso confirmado nesta contribuição ao T2. [T1 — Declaração sobre Uso de IA Generativa](../README.md#6-declaração-sobre-uso-de-ia-generativa)
