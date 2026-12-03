# Comparação de cenários (contrafactuais)

| Cenário | Táticas do Scalper | Modos da Plataforma | Un. bots (total) | Justiça média | Lucro Scalper (R$) | Custo defesa (R$) |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: |
| [adaptativos](adaptativos/relatorio.md) | flood_ip_unico ×2 → proxies_distribuidos ×2 → navegador_headless ×2 → identidades_reais ×3 → navegador_headless ×2 → identidades_reais | fifo → rate_limit_ip ×2 → fila_pow_token ×2 → sorteio_identidade ×3 → fila_pow_token ×2 → sorteio_identidade ×2 | 347 | 71% | 187,600 | 43,000 |
| [adaptativos_outra_seed](adaptativos_outra_seed/relatorio.md) | flood_ip_unico ×2 → proxies_distribuidos ×2 → navegador_headless ×2 → identidades_reais ×3 → navegador_headless ×2 → flood_ip_unico | fifo → rate_limit_ip ×2 → fila_pow_token ×2 → sorteio_identidade ×3 → fila_pow_token ×2 → sorteio_identidade ×2 | 324 | 73% | 180,850 | 43,000 |
| [plataforma_estatica_fifo](plataforma_estatica_fifo/relatorio.md) | flood_ip_unico ×12 | fifo ×12 | 1200 | 0% | 838,200 | 0 |
| [plataforma_estatica_sorteio](plataforma_estatica_sorteio/relatorio.md) | flood_ip_unico → identidades_reais ×9 → proxies_distribuidos → identidades_reais | sorteio_identidade ×12 | 204 | 83% | 46,150 | 72,000 |
| [scalper_estatico_flood](scalper_estatico_flood/relatorio.md) | flood_ip_unico ×12 | fifo → rate_limit_ip ×11 | 155 | 87% | 106,700 | 5,500 |
