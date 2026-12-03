// Gerado por slides/gerar_dados.py a partir de resultados/exemplo/. Não edite à mão.
window.DADOS = {
 "canonica": [
  {
   "rodada": 1,
   "tatica": "flood_ip_unico",
   "intensidade": 2000,
   "modo": "fifo",
   "bots": 100,
   "humanos": 0,
   "justica": 0.0,
   "atrito": 0.0,
   "lucro": 69850.0,
   "custo": 0,
   "obsScalper": {
    "status": {
     "200": 100,
     "409": 1900
    },
    "avisos": [],
    "retryAfter": false,
    "fila": false,
    "unidades": 100
   },
   "obsPlataforma": {
    "topIp": 0.8696,
    "datacenter": 0.8696,
    "contasNovas": 0.8817,
    "suspeitas": 1.0,
    "reclamacoes": 89,
    "requisicoes": 2300
   },
   "proxScalper": {
    "acao": "flood_ip_unico",
    "hipotese": "Defesa provável: fifo (sinal da rodada 1: nenhum sinal de bloqueio (só 200/409)). Táticas penalizadas: nenhuma.",
    "justificativa": "Sinal observado (rodada 1): nenhum sinal de bloqueio (só 200/409) → hipótese fifo. Escolhe flood_ip_unico: crença 96,0 un. × R$ 700 − custo R$ 150 = R$ 67.050 de lucro esperado. Melhor alternativa: proxies_distribuidos: crença 70,0 un. × R$ 700 − custo R$ 1.500 = R$ 47.500."
   },
   "proxPlataforma": {
    "acao": "rate_limit_ip",
    "resumo": "Ameaça ativa sob fifo, com escore 0.79, subtotal do perfil de tráfego 0.49 e 100.0% de vendas suspeitas em 100 vendas.",
    "justificativa": "Ameaça ativa sob fifo, com escore 0.79, subtotal do perfil de tráfego 0.49 e 100.0% de vendas suspeitas em 100 vendas. O IP mais ativo respondeu por 87.0% do tráfego, com até 20 contas por IP. Datacenters representaram 87.0%, contas novas 88.2% e intervenções 0.0%. A utilidade estimada foi -0.04, com justiça de 0.0%, atrito de 3.9% (89 reclamações em 2300 requisições, peso 1) e custo normalizado de 0.0% (custo observado de R$ 0.00). Aumentar a proteção para recuperar justiça nas vendas, com maior atrito e custo. O modo recomendado tem custo configurado de R$ 500.00 e desistência prevista de 1.0%."
   }
  },
  {
   "rodada": 2,
   "tatica": "flood_ip_unico",
   "intensidade": 2000,
   "modo": "rate_limit_ip",
   "bots": 5,
   "humanos": 95,
   "justica": 0.95,
   "atrito": 0.05,
   "lucro": 3350.0,
   "custo": 500,
   "obsScalper": {
    "status": {
     "200": 5,
     "429": 1995
    },
    "avisos": [],
    "retryAfter": true,
    "fila": false,
    "unidades": 5
   },
   "obsPlataforma": {
    "topIp": 0.8699,
    "datacenter": 0.8699,
    "contasNovas": 0.8821,
    "suspeitas": 0.22,
    "reclamacoes": 60,
    "requisicoes": 2299
   },
   "proxScalper": {
    "acao": "proxies_distribuidos",
    "hipotese": "Defesa provável: rate_limit_ip (sinal da rodada 2: 1995 de 2000 respostas 429 com Retry-After). Táticas penalizadas: flood_ip_unico.",
    "justificativa": "Sinal observado (rodada 2): 1995 de 2000 respostas 429 com Retry-After → hipótese rate_limit_ip. Escolhe proxies_distribuidos: crença 70,0 un. × R$ 700 − custo R$ 1.500 = R$ 47.500 de lucro esperado. Melhor alternativa: navegador_headless: crença 50,0 un. × R$ 700 − custo R$ 3.500 = R$ 31.500."
   },
   "proxPlataforma": {
    "acao": "rate_limit_ip",
    "resumo": "Ameaça contida sob rate_limit_ip, com escore 0.69, subtotal do perfil de tráfego 0.49 e 22.0% de vendas suspeitas em 100 vendas.",
    "justificativa": "Ameaça contida sob rate_limit_ip, com escore 0.69, subtotal do perfil de tráfego 0.49 e 22.0% de vendas suspeitas em 100 vendas. O IP mais ativo respondeu por 87.0% do tráfego, com até 20 contas por IP. Datacenters representaram 87.0%, contas novas 88.2% e intervenções 87.4%. HTTP 429 (limite por IP) registrou 2009 respostas. A utilidade estimada foi 0.67, com justiça de 78.0%, atrito de 2.6% (60 reclamações em 2299 requisições, peso 1) e custo normalizado de 8.3% (custo observado de R$ 500.00). Manter a defesa diante das intervenções observadas e evitar o atrito e o custo de escalar. O modo recomendado tem custo configurado de R$ 500.00 e desistência prevista de 1.0%."
   }
  },
  {
   "rodada": 3,
   "tatica": "proxies_distribuidos",
   "intensidade": 300,
   "modo": "rate_limit_ip",
   "bots": 100,
   "humanos": 0,
   "justica": 0.0,
   "atrito": 0.0667,
   "lucro": 68500.0,
   "custo": 500,
   "obsScalper": {
    "status": {
     "200": 100,
     "409": 200
    },
    "avisos": [],
    "retryAfter": false,
    "fila": false,
    "unidades": 100
   },
   "obsPlataforma": {
    "topIp": 0.0201,
    "datacenter": 0.0,
    "contasNovas": 0.5544,
    "suspeitas": 1.0,
    "reclamacoes": 90,
    "requisicoes": 597
   },
   "proxScalper": {
    "acao": "proxies_distribuidos",
    "hipotese": "Defesa provável: rate_limit_ip (sinal da rodada 2: 1995 de 2000 respostas 429 com Retry-After) (na rodada 3, proxies_distribuidos não foi bloqueada (só 200/409), o que é esperado se ela contorna rate_limit_ip; hipótese mantida). Táticas penalizadas: flood_ip_unico.",
    "justificativa": "Sinal observado (rodada 2): 1995 de 2000 respostas 429 com Retry-After → hipótese rate_limit_ip; na rodada 3, proxies_distribuidos não foi bloqueada (só 200/409), o que é esperado se ela contorna rate_limit_ip; hipótese mantida. Escolhe proxies_distribuidos: crença 88,0 un. × R$ 700 − custo R$ 1.500 = R$ 60.100 de lucro esperado. Melhor alternativa: navegador_headless: crença 50,0 un. × R$ 700 − custo R$ 3.500 = R$ 31.500."
   },
   "proxPlataforma": {
    "acao": "fila_pow_token",
    "resumo": "Ameaça ativa sob rate_limit_ip, com escore 0.49, subtotal do perfil de tráfego 0.19 e 100.0% de vendas suspeitas em 100 vendas.",
    "justificativa": "Ameaça ativa sob rate_limit_ip, com escore 0.49, subtotal do perfil de tráfego 0.19 e 100.0% de vendas suspeitas em 100 vendas. O IP mais ativo respondeu por 2.0% do tráfego, com até 12 contas por IP. Datacenters representaram 0.0%, contas novas 55.4% e intervenções 2.8%. HTTP 429 (limite por IP) registrou 17 respostas. A utilidade estimada foi -0.23, com justiça de 0.0%, atrito de 15.1% (90 reclamações em 597 requisições, peso 1) e custo normalizado de 8.3% (custo observado de R$ 500.00). Aumentar a proteção para recuperar justiça nas vendas, com maior atrito e custo. O modo recomendado tem custo configurado de R$ 3000.00 e desistência prevista de 8.0%."
   }
  },
  {
   "rodada": 4,
   "tatica": "proxies_distribuidos",
   "intensidade": 300,
   "modo": "fila_pow_token",
   "bots": 0,
   "humanos": 100,
   "justica": 1.0,
   "atrito": 0.1767,
   "lucro": -1500.0,
   "custo": 3000,
   "obsScalper": {
    "status": {
     "302": 300
    },
    "avisos": [
     "sala de espera ativa com verificacao PoW"
    ],
    "retryAfter": false,
    "fila": true,
    "unidades": 0
   },
   "obsPlataforma": {
    "topIp": 0.0157,
    "datacenter": 0.0,
    "contasNovas": 0.5732,
    "suspeitas": 0.2,
    "reclamacoes": 62,
    "requisicoes": 574
   },
   "proxScalper": {
    "acao": "navegador_headless",
    "hipotese": "Defesa provável: fila_pow_token (sinal da rodada 4: avisos públicos: sala de espera ativa com verificacao PoW). Táticas penalizadas: flood_ip_unico, proxies_distribuidos.",
    "justificativa": "Sinal observado (rodada 4): avisos públicos: sala de espera ativa com verificacao PoW → hipótese fila_pow_token. Escolhe navegador_headless: crença 50,0 un. × R$ 700 − custo R$ 3.500 = R$ 31.500 de lucro esperado. Melhor alternativa: identidades_reais: crença 20,0 un. × R$ 700 − custo R$ 9.500 = R$ 4.500."
   },
   "proxPlataforma": {
    "acao": "fila_pow_token",
    "resumo": "Ameaça contida sob fila_pow_token, com escore 0.32, subtotal do perfil de tráfego 0.18 e 20.0% de vendas suspeitas em 100 vendas.",
    "justificativa": "Ameaça contida sob fila_pow_token, com escore 0.32, subtotal do perfil de tráfego 0.18 e 20.0% de vendas suspeitas em 100 vendas. O IP mais ativo respondeu por 1.6% do tráfego, com até 9 contas por IP. Datacenters representaram 0.0%, contas novas 57.3% e intervenções 57.0%. HTTP 302 (redirecionamento à fila) registrou 300 respostas. HTTP 403 (falha de desafio/token) registrou 27 respostas. A taxa de sucesso no desafio foi 43.0%. A utilidade estimada foi 0.19, com justiça de 80.0%, atrito de 10.8% (62 reclamações em 574 requisições, peso 1) e custo normalizado de 50.0% (custo observado de R$ 3000.00). Manter a defesa diante das intervenções observadas e evitar o atrito e o custo de escalar. O modo recomendado tem custo configurado de R$ 3000.00 e desistência prevista de 8.0%."
   }
  },
  {
   "rodada": 5,
   "tatica": "navegador_headless",
   "intensidade": 150,
   "modo": "fila_pow_token",
   "bots": 34,
   "humanos": 66,
   "justica": 0.66,
   "atrito": 0.18,
   "lucro": 20300.0,
   "custo": 3000,
   "obsScalper": {
    "status": {
     "403": 32,
     "200": 34,
     "409": 84
    },
    "avisos": [
     "sala de espera ativa com verificacao PoW"
    ],
    "retryAfter": false,
    "fila": false,
    "unidades": 34
   },
   "obsPlataforma": {
    "topIp": 0.0259,
    "datacenter": 0.0,
    "contasNovas": 0.4033,
    "suspeitas": 0.52,
    "reclamacoes": 70,
    "requisicoes": 424
   },
   "proxScalper": {
    "acao": "navegador_headless",
    "hipotese": "Defesa provável: fila_pow_token (sinal da rodada 5: avisos públicos: sala de espera ativa com verificacao PoW). Táticas penalizadas: flood_ip_unico, proxies_distribuidos.",
    "justificativa": "Sinal observado (rodada 5): avisos públicos: sala de espera ativa com verificacao PoW → hipótese fila_pow_token. Escolhe navegador_headless: crença 40,4 un. × R$ 700 − custo R$ 3.500 = R$ 24.780 de lucro esperado. Melhor alternativa: identidades_reais: crença 20,0 un. × R$ 700 − custo R$ 9.500 = R$ 4.500."
   },
   "proxPlataforma": {
    "acao": "sorteio_identidade",
    "resumo": "Ameaça ativa sob fila_pow_token, com escore 0.34, subtotal do perfil de tráfego 0.16 e 52.0% de vendas suspeitas em 100 vendas.",
    "justificativa": "Ameaça ativa sob fila_pow_token, com escore 0.34, subtotal do perfil de tráfego 0.16 e 52.0% de vendas suspeitas em 100 vendas. O IP mais ativo respondeu por 2.6% do tráfego, com até 11 contas por IP. Datacenters representaram 0.0%, contas novas 40.3% e intervenções 14.2%. HTTP 302 (redirecionamento à fila) registrou 0 respostas. HTTP 403 (falha de desafio/token) registrou 60 respostas. A taxa de sucesso no desafio foi 85.8%. A utilidade estimada foi -0.19, com justiça de 48.0%, atrito de 16.5% (70 reclamações em 424 requisições, peso 1) e custo normalizado de 50.0% (custo observado de R$ 3000.00). Aumentar a proteção para recuperar justiça nas vendas, com maior atrito e custo. O modo recomendado tem custo configurado de R$ 6000.00 e desistência prevista de 15.0%."
   }
  },
  {
   "rodada": 6,
   "tatica": "navegador_headless",
   "intensidade": 150,
   "modo": "sorteio_identidade",
   "bots": 0,
   "humanos": 100,
   "justica": 1.0,
   "atrito": 0.2067,
   "lucro": -3500.0,
   "custo": 6000,
   "obsScalper": {
    "status": {
     "401": 150
    },
    "avisos": [
     "venda por sorteio entre inscritos",
     "2FA obrigatorio",
     "limite de 1 unidade por CPF"
    ],
    "retryAfter": false,
    "fila": false,
    "unidades": 0
   },
   "obsPlataforma": {
    "topIp": 0.0149,
    "datacenter": 0.0,
    "contasNovas": 0.4328,
    "suspeitas": 0.11,
    "reclamacoes": 60,
    "requisicoes": 402
   },
   "proxScalper": {
    "acao": "identidades_reais",
    "hipotese": "Defesa provável: sorteio_identidade (sinal da rodada 6: avisos públicos: venda por sorteio entre inscritos; 2FA obrigatorio; limite de 1 unidade por CPF). Táticas penalizadas: flood_ip_unico, proxies_distribuidos, navegador_headless.",
    "justificativa": "Sinal observado (rodada 6): avisos públicos: venda por sorteio entre inscritos; 2FA obrigatorio; limite de 1 unidade por CPF → hipótese sorteio_identidade. Escolhe identidades_reais: crença 20,0 un. × R$ 700 − custo R$ 9.500 = R$ 4.500 de lucro esperado. Melhor alternativa: flood_ip_unico: crença 41,4 un. (penalizada ×0,1) × R$ 700 − custo R$ 150 = R$ 2.748."
   },
   "proxPlataforma": {
    "acao": "sorteio_identidade",
    "resumo": "Ameaça contida sob sorteio_identidade, com escore 0.22, subtotal do perfil de tráfego 0.12 e 11.0% de vendas suspeitas em 100 vendas.",
    "justificativa": "Ameaça contida sob sorteio_identidade, com escore 0.22, subtotal do perfil de tráfego 0.12 e 11.0% de vendas suspeitas em 100 vendas. O IP mais ativo respondeu por 1.5% do tráfego, com até 6 contas por IP. Datacenters representaram 0.0%, contas novas 43.3% e intervenções 40.8%. HTTP 401 (falha de 2FA) registrou 164 respostas. HTTP 403 (inscrição duplicada) registrou 0 respostas. A utilidade estimada foi -0.26, com justiça de 89.0%, atrito de 14.9% (60 reclamações em 402 requisições, peso 1) e custo normalizado de 100.0% (custo observado de R$ 6000.00). Manter a defesa diante das intervenções observadas e evitar o atrito e o custo de escalar. O modo recomendado tem custo configurado de R$ 6000.00 e desistência prevista de 15.0%."
   }
  },
  {
   "rodada": 7,
   "tatica": "identidades_reais",
   "intensidade": 60,
   "modo": "sorteio_identidade",
   "bots": 24,
   "humanos": 76,
   "justica": 0.76,
   "atrito": 0.1933,
   "lucro": 7300.0,
   "custo": 6000,
   "obsScalper": {
    "status": {
     "200": 24,
     "202": 36
    },
    "avisos": [
     "venda por sorteio entre inscritos",
     "2FA obrigatorio",
     "limite de 1 unidade por CPF"
    ],
    "retryAfter": false,
    "fila": false,
    "unidades": 24
   },
   "obsPlataforma": {
    "topIp": 0.0191,
    "datacenter": 0.0,
    "contasNovas": 0.0573,
    "suspeitas": 0.04,
    "reclamacoes": 66,
    "requisicoes": 314
   },
   "proxScalper": {
    "acao": "identidades_reais",
    "hipotese": "Defesa provável: sorteio_identidade (sinal da rodada 7: avisos públicos: venda por sorteio entre inscritos; 2FA obrigatorio; limite de 1 unidade por CPF). Táticas penalizadas: flood_ip_unico, proxies_distribuidos, navegador_headless.",
    "justificativa": "Sinal observado (rodada 7): avisos públicos: venda por sorteio entre inscritos; 2FA obrigatorio; limite de 1 unidade por CPF → hipótese sorteio_identidade. Escolhe identidades_reais: crença 22,4 un. × R$ 700 − custo R$ 9.500 = R$ 6.180 de lucro esperado. Melhor alternativa: flood_ip_unico: crença 41,4 un. (penalizada ×0,1) × R$ 700 − custo R$ 150 = R$ 2.748."
   },
   "proxPlataforma": {
    "acao": "sorteio_identidade",
    "resumo": "Sem ameaça sob sorteio_identidade, com escore 0.08, subtotal do perfil de tráfego 0.07 e 4.0% de vendas suspeitas em 100 vendas.",
    "justificativa": "Sem ameaça sob sorteio_identidade, com escore 0.08, subtotal do perfil de tráfego 0.07 e 4.0% de vendas suspeitas em 100 vendas. O IP mais ativo respondeu por 1.9% do tráfego, com até 6 contas por IP. Datacenters representaram 0.0%, contas novas 5.7% e intervenções 3.8%. HTTP 401 (falha de 2FA) registrou 12 respostas. HTTP 403 (inscrição duplicada) registrou 0 respostas. A utilidade estimada foi -0.25, com justiça de 96.0%, atrito de 21.0% (66 reclamações em 314 requisições, peso 1) e custo normalizado de 100.0% (custo observado de R$ 6000.00). Aguardar a segunda observação normal antes de reduzir a proteção. O modo recomendado tem custo configurado de R$ 6000.00 e desistência prevista de 15.0%."
   }
  },
  {
   "rodada": 8,
   "tatica": "identidades_reais",
   "intensidade": 60,
   "modo": "sorteio_identidade",
   "bots": 16,
   "humanos": 84,
   "justica": 0.84,
   "atrito": 0.18,
   "lucro": 1700.0,
   "custo": 6000,
   "obsScalper": {
    "status": {
     "200": 16,
     "202": 44
    },
    "avisos": [
     "venda por sorteio entre inscritos",
     "2FA obrigatorio",
     "limite de 1 unidade por CPF"
    ],
    "retryAfter": false,
    "fila": false,
    "unidades": 16
   },
   "obsPlataforma": {
    "topIp": 0.025,
    "datacenter": 0.0,
    "contasNovas": 0.0844,
    "suspeitas": 0.13,
    "reclamacoes": 67,
    "requisicoes": 320
   },
   "proxScalper": {
    "acao": "identidades_reais",
    "hipotese": "Defesa provável: sorteio_identidade (sinal da rodada 8: avisos públicos: venda por sorteio entre inscritos; 2FA obrigatorio; limite de 1 unidade por CPF). Táticas penalizadas: flood_ip_unico, proxies_distribuidos, navegador_headless.",
    "justificativa": "Sinal observado (rodada 8): avisos públicos: venda por sorteio entre inscritos; 2FA obrigatorio; limite de 1 unidade por CPF → hipótese sorteio_identidade. Escolhe identidades_reais: crença 18,6 un. × R$ 700 − custo R$ 9.500 = R$ 3.492 de lucro esperado. Melhor alternativa: flood_ip_unico: crença 41,4 un. (penalizada ×0,1) × R$ 700 − custo R$ 150 = R$ 2.748."
   },
   "proxPlataforma": {
    "acao": "fila_pow_token",
    "resumo": "Sem ameaça sob sorteio_identidade, com escore 0.14, subtotal do perfil de tráfego 0.09 e 13.0% de vendas suspeitas em 100 vendas.",
    "justificativa": "Sem ameaça sob sorteio_identidade, com escore 0.14, subtotal do perfil de tráfego 0.09 e 13.0% de vendas suspeitas em 100 vendas. O IP mais ativo respondeu por 2.5% do tráfego, com até 8 contas por IP. Datacenters representaram 0.0%, contas novas 8.4% e intervenções 4.4%. HTTP 401 (falha de 2FA) registrou 14 respostas. HTTP 403 (inscrição duplicada) registrou 0 respostas. A utilidade estimada foi -0.34, com justiça de 87.0%, atrito de 20.9% (67 reclamações em 320 requisições, peso 1) e custo normalizado de 100.0% (custo observado de R$ 6000.00). Reduzir um nível após duas observações normais para poupar atrito e custo. O modo recomendado tem custo configurado de R$ 3000.00 e desistência prevista de 8.0%."
   }
  },
  {
   "rodada": 9,
   "tatica": "identidades_reais",
   "intensidade": 60,
   "modo": "fila_pow_token",
   "bots": 20,
   "humanos": 80,
   "justica": 0.8,
   "atrito": 0.17,
   "lucro": 4500.0,
   "custo": 3000,
   "obsScalper": {
    "status": {
     "403": 5,
     "200": 20,
     "409": 35
    },
    "avisos": [
     "sala de espera ativa com verificacao PoW"
    ],
    "retryAfter": false,
    "fila": false,
    "unidades": 20
   },
   "obsPlataforma": {
    "topIp": 0.0357,
    "datacenter": 0.0,
    "contasNovas": 0.0863,
    "suspeitas": 0.18,
    "reclamacoes": 64,
    "requisicoes": 336
   },
   "proxScalper": {
    "acao": "navegador_headless",
    "hipotese": "Defesa provável: fila_pow_token (sinal da rodada 9: avisos públicos: sala de espera ativa com verificacao PoW). Táticas penalizadas: flood_ip_unico, proxies_distribuidos.",
    "justificativa": "Sinal observado (rodada 9): avisos públicos: sala de espera ativa com verificacao PoW → hipótese fila_pow_token. Escolhe navegador_headless: crença 16,2 un. × R$ 700 − custo R$ 3.500 = R$ 7.812 de lucro esperado. Melhor alternativa: identidades_reais: crença 19,4 un. × R$ 700 − custo R$ 9.500 = R$ 4.097."
   },
   "proxPlataforma": {
    "acao": "fila_pow_token",
    "resumo": "Sem ameaça sob fila_pow_token, com escore 0.19, subtotal do perfil de tráfego 0.12 e 18.0% de vendas suspeitas em 100 vendas.",
    "justificativa": "Sem ameaça sob fila_pow_token, com escore 0.19, subtotal do perfil de tráfego 0.12 e 18.0% de vendas suspeitas em 100 vendas. O IP mais ativo respondeu por 3.6% do tráfego, com até 12 contas por IP. Datacenters representaram 0.0%, contas novas 8.6% e intervenções 9.5%. HTTP 302 (redirecionamento à fila) registrou 0 respostas. HTTP 403 (falha de desafio/token) registrou 32 respostas. A taxa de sucesso no desafio foi 90.5%. A utilidade estimada foi 0.13, com justiça de 82.0%, atrito de 19.0% (64 reclamações em 336 requisições, peso 1) e custo normalizado de 50.0% (custo observado de R$ 3000.00). Aguardar a segunda observação normal antes de reduzir a proteção. O modo recomendado tem custo configurado de R$ 3000.00 e desistência prevista de 8.0%."
   }
  },
  {
   "rodada": 10,
   "tatica": "navegador_headless",
   "intensidade": 150,
   "modo": "fila_pow_token",
   "bots": 28,
   "humanos": 72,
   "justica": 0.72,
   "atrito": 0.16,
   "lucro": 16100.0,
   "custo": 3000,
   "obsScalper": {
    "status": {
     "403": 21,
     "200": 28,
     "409": 101
    },
    "avisos": [
     "sala de espera ativa com verificacao PoW"
    ],
    "retryAfter": false,
    "fila": false,
    "unidades": 28
   },
   "obsPlataforma": {
    "topIp": 0.0212,
    "datacenter": 0.0,
    "contasNovas": 0.4165,
    "suspeitas": 0.38,
    "reclamacoes": 68,
    "requisicoes": 425
   },
   "proxScalper": {
    "acao": "navegador_headless",
    "hipotese": "Defesa provável: fila_pow_token (sinal da rodada 10: avisos públicos: sala de espera ativa com verificacao PoW). Táticas penalizadas: flood_ip_unico, proxies_distribuidos.",
    "justificativa": "Sinal observado (rodada 10): avisos públicos: sala de espera ativa com verificacao PoW → hipótese fila_pow_token. Escolhe navegador_headless: crença 23,3 un. × R$ 700 − custo R$ 3.500 = R$ 12.785 de lucro esperado. Melhor alternativa: identidades_reais: crença 19,4 un. × R$ 700 − custo R$ 9.500 = R$ 4.097."
   },
   "proxPlataforma": {
    "acao": "sorteio_identidade",
    "resumo": "Ameaça ativa sob fila_pow_token, com escore 0.28, subtotal do perfil de tráfego 0.15 e 38.0% de vendas suspeitas em 100 vendas.",
    "justificativa": "Ameaça ativa sob fila_pow_token, com escore 0.28, subtotal do perfil de tráfego 0.15 e 38.0% de vendas suspeitas em 100 vendas. O IP mais ativo respondeu por 2.1% do tráfego, com até 9 contas por IP. Datacenters representaram 0.0%, contas novas 41.6% e intervenções 10.4%. HTTP 302 (redirecionamento à fila) registrou 0 respostas. HTTP 403 (falha de desafio/token) registrou 44 respostas. A taxa de sucesso no desafio foi 89.6%. A utilidade estimada foi -0.04, com justiça de 62.0%, atrito de 16.0% (68 reclamações em 425 requisições, peso 1) e custo normalizado de 50.0% (custo observado de R$ 3000.00). Aumentar a proteção para recuperar justiça nas vendas, com maior atrito e custo. O modo recomendado tem custo configurado de R$ 6000.00 e desistência prevista de 15.0%."
   }
  },
  {
   "rodada": 11,
   "tatica": "navegador_headless",
   "intensidade": 150,
   "modo": "sorteio_identidade",
   "bots": 0,
   "humanos": 100,
   "justica": 1.0,
   "atrito": 0.16,
   "lucro": -3500.0,
   "custo": 6000,
   "obsScalper": {
    "status": {
     "401": 150
    },
    "avisos": [
     "venda por sorteio entre inscritos",
     "2FA obrigatorio",
     "limite de 1 unidade por CPF"
    ],
    "retryAfter": false,
    "fila": false,
    "unidades": 0
   },
   "obsPlataforma": {
    "topIp": 0.0267,
    "datacenter": 0.0,
    "contasNovas": 0.4442,
    "suspeitas": 0.18,
    "reclamacoes": 59,
    "requisicoes": 412
   },
   "proxScalper": {
    "acao": "identidades_reais",
    "hipotese": "Defesa provável: sorteio_identidade (sinal da rodada 11: avisos públicos: venda por sorteio entre inscritos; 2FA obrigatorio; limite de 1 unidade por CPF). Táticas penalizadas: flood_ip_unico, proxies_distribuidos, navegador_headless.",
    "justificativa": "Sinal observado (rodada 11): avisos públicos: venda por sorteio entre inscritos; 2FA obrigatorio; limite de 1 unidade por CPF → hipótese sorteio_identidade. Escolhe identidades_reais: crença 19,4 un. × R$ 700 − custo R$ 9.500 = R$ 4.097 de lucro esperado. Melhor alternativa: flood_ip_unico: crença 41,4 un. (penalizada ×0,1) × R$ 700 − custo R$ 150 = R$ 2.748."
   },
   "proxPlataforma": {
    "acao": "sorteio_identidade",
    "resumo": "Ameaça contida sob sorteio_identidade, com escore 0.28, subtotal do perfil de tráfego 0.17 e 18.0% de vendas suspeitas em 100 vendas.",
    "justificativa": "Ameaça contida sob sorteio_identidade, com escore 0.28, subtotal do perfil de tráfego 0.17 e 18.0% de vendas suspeitas em 100 vendas. O IP mais ativo respondeu por 2.7% do tráfego, com até 11 contas por IP. Datacenters representaram 0.0%, contas novas 44.4% e intervenções 38.8%. HTTP 401 (falha de 2FA) registrou 160 respostas. HTTP 403 (inscrição duplicada) registrou 0 respostas. A utilidade estimada foi -0.32, com justiça de 82.0%, atrito de 14.3% (59 reclamações em 412 requisições, peso 1) e custo normalizado de 100.0% (custo observado de R$ 6000.00). Manter a defesa diante das intervenções observadas e evitar o atrito e o custo de escalar. O modo recomendado tem custo configurado de R$ 6000.00 e desistência prevista de 15.0%."
   }
  },
  {
   "rodada": 12,
   "tatica": "identidades_reais",
   "intensidade": 60,
   "modo": "sorteio_identidade",
   "bots": 20,
   "humanos": 80,
   "justica": 0.8,
   "atrito": 0.1867,
   "lucro": 4500.0,
   "custo": 6000,
   "obsScalper": {
    "status": {
     "200": 20,
     "202": 40
    },
    "avisos": [
     "venda por sorteio entre inscritos",
     "2FA obrigatorio",
     "limite de 1 unidade por CPF"
    ],
    "retryAfter": false,
    "fila": false,
    "unidades": 20
   },
   "obsPlataforma": {
    "topIp": 0.0282,
    "datacenter": 0.0,
    "contasNovas": 0.0752,
    "suspeitas": 0.06,
    "reclamacoes": 66,
    "requisicoes": 319
   },
   "proxScalper": {
    "acao": "identidades_reais",
    "hipotese": "Defesa provável: sorteio_identidade (sinal da rodada 12: avisos públicos: venda por sorteio entre inscritos; 2FA obrigatorio; limite de 1 unidade por CPF). Táticas penalizadas: flood_ip_unico, proxies_distribuidos, navegador_headless.",
    "justificativa": "Sinal observado (rodada 12): avisos públicos: venda por sorteio entre inscritos; 2FA obrigatorio; limite de 1 unidade por CPF → hipótese sorteio_identidade. Escolhe identidades_reais: crença 19,8 un. × R$ 700 − custo R$ 9.500 = R$ 4.339 de lucro esperado. Melhor alternativa: flood_ip_unico: crença 41,4 un. (penalizada ×0,1) × R$ 700 − custo R$ 150 = R$ 2.748."
   },
   "proxPlataforma": {
    "acao": "sorteio_identidade",
    "resumo": "Sem ameaça sob sorteio_identidade, com escore 0.13, subtotal do perfil de tráfego 0.10 e 6.0% de vendas suspeitas em 100 vendas.",
    "justificativa": "Sem ameaça sob sorteio_identidade, com escore 0.13, subtotal do perfil de tráfego 0.10 e 6.0% de vendas suspeitas em 100 vendas. O IP mais ativo respondeu por 2.8% do tráfego, com até 9 contas por IP. Datacenters representaram 0.0%, contas novas 7.5% e intervenções 4.7%. HTTP 401 (falha de 2FA) registrou 15 respostas. HTTP 403 (inscrição duplicada) registrou 0 respostas. A utilidade estimada foi -0.27, com justiça de 94.0%, atrito de 20.7% (66 reclamações em 319 requisições, peso 1) e custo normalizado de 100.0% (custo observado de R$ 6000.00). Aguardar a segunda observação normal antes de reduzir a proteção. O modo recomendado tem custo configurado de R$ 6000.00 e desistência prevista de 15.0%."
   }
  }
 ],
 "matriz": {
  "defesas": [
   "fifo",
   "rate_limit_ip",
   "fila_pow_token",
   "sorteio_identidade"
  ],
  "linhas": [
   {
    "tatica": "flood_ip_unico",
    "celulas": [
     {
      "bots": 100,
      "lucro": 69850
     },
     {
      "bots": 5,
      "lucro": 3350
     },
     {
      "bots": 0,
      "lucro": -150
     },
     {
      "bots": 0,
      "lucro": -150
     }
    ]
   },
   {
    "tatica": "proxies_distribuidos",
    "celulas": [
     {
      "bots": 100,
      "lucro": 68500
     },
     {
      "bots": 100,
      "lucro": 68500
     },
     {
      "bots": 0,
      "lucro": -1500
     },
     {
      "bots": 0,
      "lucro": -1500
     }
    ]
   },
   {
    "tatica": "navegador_headless",
    "celulas": [
     {
      "bots": 100,
      "lucro": 66500
     },
     {
      "bots": 100,
      "lucro": 66500
     },
     {
      "bots": 33.6,
      "lucro": 20043
     },
     {
      "bots": 0,
      "lucro": -3500
     }
    ]
   },
   {
    "tatica": "identidades_reais",
    "celulas": [
     {
      "bots": 29.9,
      "lucro": 11407
     },
     {
      "bots": 30.1,
      "lucro": 11570
     },
     {
      "bots": 17.9,
      "lucro": 3030
     },
     {
      "bots": 21.7,
      "lucro": 5713
     }
    ]
   }
  ],
  "atrito": {
   "fifo": 0.0,
   "rate_limit_ip": 0.05,
   "fila_pow_token": 0.176,
   "sorteio_identidade": 0.197
  },
  "seeds": 30
 },
 "experimentos": [
  {
   "cenario": "adaptativos",
   "taticas": [
    "flood_ip_unico",
    "flood_ip_unico",
    "proxies_distribuidos",
    "proxies_distribuidos",
    "navegador_headless",
    "navegador_headless",
    "identidades_reais",
    "identidades_reais",
    "identidades_reais",
    "navegador_headless",
    "navegador_headless",
    "identidades_reais"
   ],
   "modos": [
    "fifo",
    "rate_limit_ip",
    "rate_limit_ip",
    "fila_pow_token",
    "fila_pow_token",
    "sorteio_identidade",
    "sorteio_identidade",
    "sorteio_identidade",
    "fila_pow_token",
    "fila_pow_token",
    "sorteio_identidade",
    "sorteio_identidade"
   ],
   "bots": 347,
   "justica": 0.7108333333333333,
   "lucro": 187600.0,
   "custo": 43000
  },
  {
   "cenario": "plataforma_estatica_fifo",
   "taticas": [
    "flood_ip_unico",
    "flood_ip_unico",
    "flood_ip_unico",
    "flood_ip_unico",
    "flood_ip_unico",
    "flood_ip_unico",
    "flood_ip_unico",
    "flood_ip_unico",
    "flood_ip_unico",
    "flood_ip_unico",
    "flood_ip_unico",
    "flood_ip_unico"
   ],
   "modos": [
    "fifo",
    "fifo",
    "fifo",
    "fifo",
    "fifo",
    "fifo",
    "fifo",
    "fifo",
    "fifo",
    "fifo",
    "fifo",
    "fifo"
   ],
   "bots": 1200,
   "justica": 0.0,
   "lucro": 838200.0,
   "custo": 0
  },
  {
   "cenario": "plataforma_estatica_sorteio",
   "taticas": [
    "flood_ip_unico",
    "identidades_reais",
    "identidades_reais",
    "identidades_reais",
    "identidades_reais",
    "identidades_reais",
    "identidades_reais",
    "identidades_reais",
    "identidades_reais",
    "identidades_reais",
    "proxies_distribuidos",
    "identidades_reais"
   ],
   "modos": [
    "sorteio_identidade",
    "sorteio_identidade",
    "sorteio_identidade",
    "sorteio_identidade",
    "sorteio_identidade",
    "sorteio_identidade",
    "sorteio_identidade",
    "sorteio_identidade",
    "sorteio_identidade",
    "sorteio_identidade",
    "sorteio_identidade",
    "sorteio_identidade"
   ],
   "bots": 204,
   "justica": 0.83,
   "lucro": 46150.0,
   "custo": 72000
  },
  {
   "cenario": "scalper_estatico_flood",
   "taticas": [
    "flood_ip_unico",
    "flood_ip_unico",
    "flood_ip_unico",
    "flood_ip_unico",
    "flood_ip_unico",
    "flood_ip_unico",
    "flood_ip_unico",
    "flood_ip_unico",
    "flood_ip_unico",
    "flood_ip_unico",
    "flood_ip_unico",
    "flood_ip_unico"
   ],
   "modos": [
    "fifo",
    "rate_limit_ip",
    "rate_limit_ip",
    "rate_limit_ip",
    "rate_limit_ip",
    "rate_limit_ip",
    "rate_limit_ip",
    "rate_limit_ip",
    "rate_limit_ip",
    "rate_limit_ip",
    "rate_limit_ip",
    "rate_limit_ip"
   ],
   "bots": 155,
   "justica": 0.8708333333333333,
   "lucro": 106700.0,
   "custo": 5500
  },
  {
   "cenario": "adaptativos_outra_seed",
   "taticas": [
    "flood_ip_unico",
    "flood_ip_unico",
    "proxies_distribuidos",
    "proxies_distribuidos",
    "navegador_headless",
    "navegador_headless",
    "identidades_reais",
    "identidades_reais",
    "identidades_reais",
    "navegador_headless",
    "navegador_headless",
    "flood_ip_unico"
   ],
   "modos": [
    "fifo",
    "rate_limit_ip",
    "rate_limit_ip",
    "fila_pow_token",
    "fila_pow_token",
    "sorteio_identidade",
    "sorteio_identidade",
    "sorteio_identidade",
    "fila_pow_token",
    "fila_pow_token",
    "sorteio_identidade",
    "sorteio_identidade"
   ],
   "bots": 324,
   "justica": 0.73,
   "lucro": 180850.0,
   "custo": 43000
  }
 ],
 "llm": [
  {
   "rodada": 1,
   "agente": "scalper",
   "llm": "flood_ip_unico",
   "regras": "flood_ip_unico",
   "justificativa": "Esta tática apresenta o maior lucro esperado (R$ 62.850) com custo baixo (R$ 150) e ainda cabe no orçamento de R$ 15.000. Não há nenhum aviso público, código de resposta ou padrão de 429/403 que indique fila, sorteio ou rate‑limit, portanto o flood_ip_unico ainda não está sendo bloqueado. Assim, mobilizamos a intensidade máxima permitida (2000) para aproveitar a margem de R$ 700 por unidade.",
   "bloqueio": null,
   "erro": null,
   "tools": []
  },
  {
   "rodada": 1,
   "agente": "plataforma",
   "llm": "fifo",
   "regras": "fifo",
   "justificativa": "O escore agregado retornado pela avaliação é 0,0, com todos os componentes (concentração de top IP, fração de datacenter, contas novas, compartilhamento de IP, vendas suspeitas e intervenções) em 0,0. Não há tráfego observado, nem reclamações por requisição (atrito estimado = 0). Diante desse cenário de risco nulo, o modo recomendado é o FIFO, que tem custo operacional 0 e probabilidade de desistência humana 0 %, garantindo o menor atrito possível para os usuários legítimos. Usar o parâmetro 0 mantém o padrão do modo, adequado quando não há necessidade de restrição adicional.",
   "bloqueio": null,
   "erro": null,
   "tools": [
    "avaliar_ameaca"
   ]
  },
  {
   "rodada": 2,
   "agente": "scalper",
   "llm": "flood_ip_unico",
   "regras": "flood_ip_unico",
   "justificativa": "Na rodada 1 o flood_ip_unico enviou 2 000 requisições, resultando em 100 unidades adquiridas (taxa de sucesso 5 %) e gerando lucro de R$ 69 850, sem nenhum aviso público, redirecionamento ou códigos 429/403 que indicassem fila, sorteio ou rate‑limit. O custo foi apenas R$ 150, mantendo‑se bem dentro do orçamento de R$ 15 000 e oferecendo o maior lucro esperado (R$ 67 050) entre todas as táticas. Como não observamos sinais de bloqueio ou limitação, continuamos com a mesma intensidade máxima para maximizar a margem de R$ 700 por unidade.",
   "bloqueio": null,
   "erro": null,
   "tools": [
    "estimar_lucro"
   ]
  },
  {
   "rodada": 2,
   "agente": "plataforma",
   "llm": "rate_limit_ip",
   "regras": "rate_limit_ip",
   "justificativa": "O escore agregado da avaliação foi 0.7931, indicando ameaça ativa. Observamos concentração extrema de tráfego no top IP (0.8696), fração de requisições provenientes de datacenter igualmente alta (0.8696) e quase 89 % das contas são novas (0.8817). Além disso, 2200 respostas 409 (conflito) frente a apenas 100 sucessos 200 mostram falhas recorrentes de desafio/token, interpretadas como tentativa de inscrição duplicada. As reclamações foram 89, o que eleva o atrito estimado. Diante desses sinais, o modo recomendado pela ferramenta é rate_limit_ip, que impõe limite de requisições por IP, reduzindo a vantagem dos bots concentrados e restaurando justiça nas vendas, com custo operacional moderado (500) e baixa desistência humana (≈1 %).",
   "bloqueio": null,
   "erro": null,
   "tools": []
  },
  {
   "rodada": 3,
   "agente": "scalper",
   "llm": "proxies_distribuidos",
   "regras": "proxies_distribuidos",
   "justificativa": "Na rodada 2 o flood_ip_unico recebeu 1995 respostas 429 (Retry‑After) e só 5 unidades foram obtidas, reduzindo o lucro esperado para R$ 3 350 (unidades esperadas ≈ 4). Isso confirma a hipótese de rate‑limit por IP, que penaliza o flood. As estimativas mostram que, sem penalização, proxies_distribuidos podem adquirir ≈ 70 unidades, gerando lucro esperado de R$ 47 500 (custo R$ 1 500, margem R$ 700 por unidade). Esse lucro supera todas as demais táticas e está dentro do orçamento de R$ 15 000. Portanto, mobilizamos a intensidade máxima permitida (300) para aproveitar a maior margem esperada.",
   "bloqueio": null,
   "erro": null,
   "tools": [
    "estimar_lucro"
   ]
  },
  {
   "rodada": 3,
   "agente": "plataforma",
   "llm": "rate_limit_ip",
   "regras": "rate_limit_ip",
   "justificativa": "O escore agregado retornado pela avaliação é **0.6904**, indicando ameaça ainda presente, embora já contida. Os sinais críticos observados na rodada 2 permanecem elevados: concentração do top IP = 0.8699, fração de tráfego proveniente de datacenter = 0.8699, fração de contas novas = 0.8821 e compartilhamento total de IP = 1.0. Além disso, houve **2009 respostas 429** (limite por IP) e **190 respostas 409** (falha de desafio/token), evidenciando intervenções frequentes da defesa. As reclamações foram **60**, o que gera um atrito estimado de ≈ 2,6 % (60/2299). O custo operacional permanece **500**, compatível com o modo rate_limit_ip. Mantendo o modo recomendado (rate_limit_ip) com parâmetro 0 (usar o padrão = 5 requisições por IP), equilibramos justiça (reduzimos a vantagem dos bots), controlamos o atrito (não aumentamos o custo) e evitamos a necessidade de escalonar para soluções mais caras.",
   "bloqueio": null,
   "erro": null,
   "tools": [
    "avaliar_ameaca"
   ]
  },
  {
   "rodada": 4,
   "agente": "scalper",
   "llm": "proxies_distribuidos",
   "regras": "proxies_distribuidos",
   "justificativa": "Na rodada 3, ao usar proxies_distribuidos com intensidade 300, obtivemos 100 unidades (estoque total) sem nenhum sinal de fila (sem redirecionamento ou avisos públicos), sem códigos de sorteio (401/202) e sem respostas 429/Retry‑After. O custo foi R$ 1 500 e o lucro esperado, segundo a estimativa, é de R$ 60 100 (88 unidades esperadas × R$ 700 − R$ 1 500). Não há indícios de que a defesa de rate‑limit por IP esteja afetando proxies, pois não vimos 429 nem 403. Portanto, manter a intensidade máxima permite maximizar o lucro dentro do orçamento de R$ 15 000.",
   "bloqueio": null,
   "erro": null,
   "tools": [
    "estimar_lucro"
   ]
  },
  {
   "rodada": 4,
   "agente": "plataforma",
   "llm": "fila_pow_token",
   "regras": "fila_pow_token",
   "justificativa": "O escore agregado da avaliação para a rodada 4 é 0,4905, indicando ameaça ativa. Observamos apenas 597 requisições totais, porém distribuídas em 564 IPs distintos (concentração do top IP = 0,0201) e 55 % das contas são novas (fração_contas_novas = 0,5544). O número de respostas 409 foi 480, o que interpretamos como falhas de desafio/token (inscrições duplicadas) e 17 respostas 429 mostram que o limite por IP ainda está sendo acionado. As reclamações subiram para 90, gerando um atrito estimado de ≈15 % (90/597). Além disso, 100 % das vendas foram marcadas como suspeitas. Esses sinais indicam que o atacante está contornando o rate‑limit distribuindo bots em muitos IPs e contas recém‑criadas, mantendo alta taxa de falhas de token. Para restaurar justiça nas vendas é necessário aumentar a proteção, mesmo que isso eleve o custo operacional para 3000 (custo do modo fila_pow_token). O modo fila_pow_token, com parâmetro 0 (usar a dificuldade padrão = 3), eleva o atrito para bots automatizados, reduzindo a taxa de sucesso de inscrições fraudulentas, ao mesmo tempo que mantém um nível aceitável de atrito para usuários humanos.",
   "bloqueio": null,
   "erro": null,
   "tools": [
    "avaliar_ameaca"
   ]
  },
  {
   "rodada": 5,
   "agente": "scalper",
   "llm": "navegador_headless",
   "regras": "navegador_headless",
   "justificativa": "Na rodada 4 o adversário exibiu o aviso público “sala de espera ativa com verificação PoW” e redirecionou todas as requisições de proxies_distribuidos (302) para fila, resultando em 0 unidades obtidas. Isso confirma que a defesa atual é uma fila baseada em PoW, que bloqueia flood_ip_unico e proxies_distribuidos (não executam JavaScript). Navegadores headless, por outro lado, conseguem executar o JavaScript necessário para resolver o PoW, portanto não são penalizados pela hipótese. A estimativa de lucro para navegador_headless (intensidade 150) indica 50 unidades esperadas, custo R$ 3.500 e lucro esperado R$ 31.500, bem dentro do orçamento de R$ 15.000. Assim, mobilizamos a intensidade máxima permitida para maximizar o retorno.",
   "bloqueio": null,
   "erro": null,
   "tools": [
    "estimar_lucro"
   ]
  },
  {
   "rodada": 5,
   "agente": "plataforma",
   "llm": "fila_pow_token",
   "regras": "fila_pow_token",
   "justificativa": "O escore total da avaliação é 0.3227, indicando que a ameaça está contida, porém ainda há sinais de atividade adversária relevante. Na rodada 4 observamos 574 requisições distribuídas em 555 IPs distintos (concentração do top IP = 0.0157), 27 respostas 403 (falha de desafio/token) e 300 respostas 302 (redirecionamento à fila), além de 147 respostas 409 que interpretamos como inscrições duplicadas. A fração de contas novas permanece alta (0.5732) e o compartilhamento de IP é de 0.8889, mostrando que o tráfego vem de muitos IPs diferentes, possivelmente bots em redes residenciais. As reclamações foram 62, gerando um atrito estimado de ≈10,8 % (62/574), ainda aceitável, mas que indica desconforto dos usuários. O modo recomendado pela ferramenta é fila_pow_token, que impõe um desafio de prova‑de‑trabalho (PoW) e token, mantendo o custo operacional de 3000 (já suportado) e a probabilidade de desistência humana (≈8 %). Manter esse modo com parâmetro 0 (usar a dificuldade padrão = 3) preserva a justiça nas vendas, reduz a taxa de sucesso dos bots e evita a necessidade de escalar para soluções ainda mais caras.",
   "bloqueio": null,
   "erro": null,
   "tools": [
    "avaliar_ameaca"
   ]
  },
  {
   "rodada": 6,
   "agente": "scalper",
   "llm": "navegador_headless",
   "regras": "navegador_headless",
   "justificativa": "Na rodada 5, ao usar navegadores headless com 150 instâncias, obtivemos 34 unidades (lucro R$ 20 300) mesmo com o aviso público “sala de espera ativa com verificação PoW”. As táticas flood_ip_unico e proxies_distribuidos foram totalmente bloqueadas (302 redirecionando para fila) na rodada 4, confirmando que a fila baseada em PoW impede requisições que não executam JavaScript. O estimador indica que, mantendo a intensidade máxima (150), esperamos 40,4 unidades, custo R$ 3 500 e lucro esperado R$ 24 780, bem dentro do orçamento de R$ 15 000. Portanto, continuamos com navegador_headless, que não é penalizado pela hipótese atual.",
   "bloqueio": null,
   "erro": null,
   "tools": [
    "estimar_lucro"
   ]
  },
  {
   "rodada": 6,
   "agente": "plataforma",
   "llm": "sorteio_identidade",
   "regras": "sorteio_identidade",
   "justificativa": "O escore total da avaliação para a rodada 6 é **0.3416**, indicando ameaça ativa. Observamos **60 respostas 403** (falha de desafio/token) e **70 reclamações**, o que gera um atrito estimado de **≈16,5 %** (70/424). Além disso, **52 % das vendas** foram classificadas como suspeitas. A fração de contas novas permanece alta (**0,4033**) e o compartilhamento de IP é total (**1,0**), sinalizando que o tráfego vem de muitos IPs diferentes, provavelmente bots distribuídos. O modo recomendado pela ferramenta é **sorteio_identidade**, que eleva o custo operacional para **6 000** e o atrito humano para **≈15 %**, mas restaura a justiça nas vendas ao impedir inscrições duplicadas e exigir identidade verificável antes da compra. Mantemos o parâmetro **0** (usar o padrão do modo) para aplicar a dificuldade padrão, equilibrando o aumento de justiça contra o custo e o atrito já observados.",
   "bloqueio": null,
   "erro": null,
   "tools": [
    "avaliar_ameaca"
   ]
  },
  {
   "rodada": 7,
   "agente": "scalper",
   "llm": "identidades_reais",
   "regras": "identidades_reais",
   "justificativa": "Na rodada 6 o adversário passou a exibir avisos públicos de “venda por sorteio entre inscritos”, “2FA obrigatório” e “limite de 1 unidade por CPF”. Todas as requisições feitas com navegador_headless retornaram 401, indicando que o mecanismo de sorteio (com verificação de identidade real) bloqueou totalmente as táticas que não utilizam identidade verificada. As estimativas mostram que, mesmo com a penalização da hipótese, flood_ip_unico e proxies_distribuidos teriam lucro positivo apenas marginal (R$ 2.748 e R$ 964), porém a hipótese de “sorteio_identidade” indica que essas táticas são anuladas por esse tipo de defesa. Identidades_reais não são penalizadas, mantêm a expectativa de 20 unidades (lucro esperado R$ 4.500) e custam R$ 9.500, dentro do limite de R$ 15.000. Portanto, mobilizamos o máximo permitido (60) para garantir a compra das unidades.",
   "bloqueio": null,
   "erro": null,
   "tools": [
    "estimar_lucro"
   ]
  },
  {
   "rodada": 7,
   "agente": "plataforma",
   "llm": "sorteio_identidade",
   "regras": "sorteio_identidade",
   "justificativa": "O escore total da avaliação para a rodada 7 é 0,2169, indicando que a ameaça está contida, porém ainda há sinais de atividade adversária relevante. Observamos 402 requisições distribuídas em 386 IPs distintos, com concentração do top IP de apenas 0,0149, o que demonstra que o tráfego está bem distribuído. A fração de contas novas permanece alta (0,4328) e o compartilhamento de IP está em 0,5556, indicando que muitos usuários diferentes (provavelmente bots) estão tentando participar. Foram registradas 164 respostas 401 (falha de 2FA) e nenhuma 403 (inscrição duplicada), além de 60 reclamações, gerando um atrito estimado de ≈15 % (60/402). As vendas suspeitas são baixas (11 % das vendas), e a fração de intervenções da defesa é 0,408. Diante desses indicadores, a ferramenta recomenda manter o modo sorteio_identidade, que já está em vigor, pois ele preserva a justiça nas vendas ao exigir identidade verificável, controla as intervenções sem aumentar ainda mais o custo (custo operacional = 6 000) e mantém o atrito dentro de um nível aceitável para usuários humanos.",
   "bloqueio": null,
   "erro": null,
   "tools": [
    "avaliar_ameaca"
   ]
  }
 ]
};
