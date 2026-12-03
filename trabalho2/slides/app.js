// Componentes interativos dos slides do T2. Os dados vêm de dados.js (gerado por gerar_dados.py).
(function () {
  "use strict";
  const D = window.DADOS;
  if (!D) {
    console.error("dados.js não encontrado: rode `uv run python slides/gerar_dados.py`.");
    return;
  }

  const TAT = {
    flood_ip_unico: "Flood (IP único)", proxies_distribuidos: "Proxies distribuídos",
    navegador_headless: "Navegador headless", identidades_reais: "Identidades reais", desistir: "Desistir",
  };
  const DEF = {
    fifo: "FIFO", rate_limit_ip: "Rate limit por IP", fila_pow_token: "Fila + PoW + token",
    sorteio_identidade: "Sorteio + 2FA",
  };
  const TAT_CURTO = { flood_ip_unico: "flood", proxies_distribuidos: "proxies", navegador_headless: "headless", identidades_reais: "ident.", desistir: "—" };
  const DEF_CURTO = { fifo: "FIFO", rate_limit_ip: "RL", fila_pow_token: "fila", sorteio_identidade: "sort." };
  const COR_TAT = { flood_ip_unico: "#fecaca", proxies_distribuidos: "#f87171", navegador_headless: "#dc2626", identidades_reais: "#7f1d1d", desistir: "#e5e7eb" };
  const COR_DEF = { fifo: "#e2e8f0", rate_limit_ip: "#93c5fd", fila_pow_token: "#3b82f6", sorteio_identidade: "#1e3a8a" };

  const $ = (id) => document.getElementById(id);
  const pct = (x) => `${Math.round(x * 100)}%`;
  const brl = (x) => `R$ ${Math.round(x).toLocaleString("pt-BR")}`;
  const esc = (s) => String(s).replace(/[&<>]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" }[c]));
  const traduzir = (txt) =>
    Object.entries({ ...TAT, ...DEF }).reduce((t, [k, v]) => t.split(k).join(v), txt);

  // ---------------------------------------------------------------- Slide 4: matriz
  function montarMatriz() {
    const m = D.matriz;
    let h = `<table class="matriz"><thead><tr><th class="linha">Tática ↓ / Defesa →</th>`;
    m.defesas.forEach((d) => (h += `<th>${DEF[d]}</th>`));
    h += `</tr></thead><tbody>`;
    m.linhas.forEach((l) => {
      h += `<tr><th class="linha">${TAT[l.tatica]}</th>`;
      l.celulas.forEach((c, j) => {
        const a = Math.max(0.06, c.bots / 100);
        const escuro = c.bots > 55;
        h += `<td data-t="${l.tatica}" data-d="${m.defesas[j]}" style="background: rgba(220,38,38,${a}); color:${escuro ? "white" : "#0f172a"}"
               title="lucro médio do Scalper: ${brl(c.lucro)}"><span class="v">${Math.round(c.bots)}</span><span class="l">${brl(c.lucro)}</span></td>`;
      });
      h += `</tr>`;
    });
    h += `<tr class="atrito"><th class="linha" style="font-weight:500">atrito p/ humanos</th>`;
    m.defesas.forEach((d) => (h += `<td>${pct(m.atrito[d])}</td>`));
    h += `</tr></tbody></table>`;
    $("matriz").innerHTML = h;
    $("matriz-legenda").textContent =
      `Unidades obtidas pelos bots (de 100) e lucro médio do Scalper em uma rodada, média de ${m.seeds} seeds, intensidade padrão de cada tática.`;

    // A "escada" é o caminho realmente percorrido na execução canônica (sem repetições).
    const caminho = [];
    D.canonica.forEach((r) => {
      const k = `${r.tatica}|${r.modo}`;
      if (!caminho.length || caminho[caminho.length - 1] !== k) caminho.push(k);
    });
    let timer = null;
    const limpar = () => {
      clearInterval(timer);
      document.querySelectorAll(".matriz td.passo").forEach((td) => {
        td.classList.remove("passo");
        td.querySelectorAll(".ordem").forEach((o) => o.remove());
      });
    };
    $("btn-escada").onclick = () => {
      limpar();
      let i = 0;
      const passo = () => {
        if (i >= Math.min(caminho.length, 7)) return clearInterval(timer);
        const [t, d] = caminho[i].split("|");
        const td = document.querySelector(`.matriz td[data-t="${t}"][data-d="${d}"]`);
        if (td) {
          td.classList.add("passo");
          td.insertAdjacentHTML("beforeend", `<span class="ordem">${i + 1}</span>`);
        }
        i++;
      };
      passo();
      timer = setInterval(passo, 700);
    };
    $("btn-escada-reset").onclick = limpar;
  }

  // ---------------------------------------------------------------- Slides 5 e 6: justificativas reais
  function montarJustificativas() {
    const r1 = D.canonica[1];
    if (r1) $("just-scalper").textContent = traduzir(r1.proxScalper.justificativa.split(" Melhor alternativa")[0]);
    const r0 = D.canonica[0];
    if (r0) $("just-plataforma").textContent = r0.proxPlataforma.justificativa.split(" A utilidade")[0];
    const pesos = [
      ["Vendas suspeitas", 30], ["IP mais ativo", 15], ["Tráfego de datacenter", 15],
      ["Contas novas", 15], ["Intervenções do modo", 15], ["Contas por IP", 10],
    ];
    $("pesos").innerHTML = pesos
      .map(([n, p]) => `<div class="peso"><span>${n}</span><div class="barra"><div style="width:${(p / 30) * 100}%"></div></div><span>${p}%</span></div>`)
      .join("");
  }

  // ---------------------------------------------------------------- Slide 7: replay
  function montarReplay() {
    const R = D.canonica;
    let atual = 0;
    let auto = null;
    let anim = null;

    $("rp-total").textContent = R.length;
    const grade = $("rp-estoque");
    grade.innerHTML = Array.from({ length: 100 }, () => `<div class="stock-dot"></div>`).join("");
    const pontos = [...grade.children];

    $("rp-linha").innerHTML = R.map(
      (r, i) => `<div class="lt-col" data-i="${i}" title="Rodada ${r.rodada}: ${TAT[r.tatica]} × ${DEF[r.modo]}">
        <div class="lt-barra"><div class="h" style="height:${r.humanos}%"></div><div class="b" style="height:${r.bots}%"></div></div>
        ${r.rodada}<br><span style="color:#dc2626">${TAT_CURTO[r.tatica]}</span><br><span style="color:#2563eb">${DEF_CURTO[r.modo]}</span></div>`
    ).join("");
    document.querySelectorAll(".lt-col").forEach((el) => (el.onclick = () => { pararAuto(); mostrar(+el.dataset.i); }));

    function tagsScalper(o) {
      const tags = Object.entries(o.status)
        .sort((a, b) => b[1] - a[1])
        .map(([s, n]) => `<span class="tag${["429", "302", "401", "403"].includes(s) ? " alerta" : ""}">${s} ×${n.toLocaleString("pt-BR")}</span>`);
      if (o.retryAfter) tags.push(`<span class="tag alerta">Retry-After</span>`);
      o.avisos.forEach((a) => tags.push(`<span class="tag alerta">aviso: ${esc(a)}</span>`));
      tags.push(`<span class="tag">obteve ${o.unidades} un.</span>`);
      return tags.join("");
    }
    function tagsPlataforma(o) {
      const t = (rot, v, lim) => `<span class="tag${v >= lim ? " alerta" : ""}">${rot} ${pct(v)}</span>`;
      return [
        t("top IP", o.topIp, 0.1), t("datacenter", o.datacenter, 0.2), t("contas novas", o.contasNovas, 0.25),
        t("vendas suspeitas", o.suspeitas, 0.35), `<span class="tag">${o.requisicoes.toLocaleString("pt-BR")} req.</span>`,
      ].join("");
    }

    function mostrar(i) {
      atual = Math.max(0, Math.min(R.length - 1, i));
      const r = R[atual];
      const ant = R[atual - 1];
      $("rp-n").textContent = r.rodada;
      $("rp-tatica").textContent = TAT[r.tatica];
      $("rp-modo").textContent = DEF[r.modo];
      $("rp-tatica").classList.toggle("mudou", !!ant && ant.tatica !== r.tatica);
      $("rp-modo").classList.toggle("mudou", !!ant && ant.modo !== r.modo);
      $("rp-bots").textContent = r.bots;
      $("rp-justica").textContent = pct(r.justica);
      $("rp-lucro").textContent = brl(r.lucro);
      $("rp-custo").textContent = brl(r.custo);
      $("rp-obs-s").innerHTML = tagsScalper(r.obsScalper);
      $("rp-obs-p").innerHTML = tagsPlataforma(r.obsPlataforma);
      $("rp-prox-s").textContent = TAT[r.proxScalper.acao];
      $("rp-prox-p").textContent = DEF[r.proxPlataforma.acao];
      $("rp-mot-s").textContent = traduzir(r.proxScalper.hipotese);
      $("rp-mot-p").textContent = traduzir(r.proxPlataforma.resumo);
      document.querySelectorAll(".lt-col").forEach((el, j) => el.classList.toggle("ativa", j === atual));

      // Preenche o estoque unidade a unidade, na proporção bots/humanos da rodada.
      clearInterval(anim);
      pontos.forEach((p) => (p.className = "stock-dot"));
      const ordem = [...Array(r.bots).fill("dot-bot"), ...Array(r.humanos).fill("dot-human")];
      let k = 0;
      anim = setInterval(() => {
        for (let n = 0; n < 5 && k < ordem.length; n++, k++) pontos[k].classList.add(ordem[k]);
        if (k >= ordem.length) clearInterval(anim);
      }, 16);
    }

    function pararAuto() {
      clearInterval(auto);
      auto = null;
      $("rp-auto").textContent = "► Reproduzir";
    }
    $("rp-ini").onclick = () => { pararAuto(); mostrar(0); };
    $("rp-ant").onclick = () => { pararAuto(); mostrar(atual - 1); };
    $("rp-prox").onclick = () => { pararAuto(); mostrar(atual + 1); };
    $("rp-auto").onclick = () => {
      if (auto) return pararAuto();
      if (atual >= R.length - 1) mostrar(0);
      $("rp-auto").textContent = "❚❚ Pausar";
      auto = setInterval(() => (atual >= R.length - 1 ? pararAuto() : mostrar(atual + 1)), 2600);
    };
    mostrar(0);
  }

  // ---------------------------------------------------------------- Slide 8: contrafactuais
  function montarContrafactuais() {
    const NOMES = {
      adaptativos: "Ambos adaptativos (seed 42)",
      plataforma_estatica_fifo: "Plataforma fixa em FIFO",
      plataforma_estatica_sorteio: "Plataforma fixa em sorteio",
      scalper_estatico_flood: "Scalper fixo em flood",
      adaptativos_outra_seed: "Ambos adaptativos (seed 43)",
    };
    const seq = (vals, cores, nomes) =>
      `<div class="seq">${vals.map((v, i) => `<div style="background:${cores[v]}" title="R${i + 1}: ${nomes[v]}"></div>`).join("")}</div>`;
    let h = `<table class="cf"><thead><tr><th>Cenário (12 rodadas)</th><th>Scalper / Plataforma por rodada</th>
      <th style="text-align:right">Un. bots</th><th style="text-align:right">Justiça</th><th style="text-align:right">Lucro Scalper</th><th style="text-align:right">Custo defesa</th></tr></thead><tbody>`;
    D.experimentos.forEach((e) => {
      h += `<tr class="${e.cenario === "adaptativos" ? "destaque" : ""}"><td>${NOMES[e.cenario] || e.cenario}</td>
        <td>${seq(e.taticas, COR_TAT, TAT)}${seq(e.modos, COR_DEF, DEF)}</td>
        <td class="num">${e.bots.toLocaleString("pt-BR")}</td><td class="num">${pct(e.justica)}</td>
        <td class="num">${brl(e.lucro)}</td><td class="num">${brl(e.custo)}</td></tr>`;
    });
    $("contrafactuais").innerHTML = h + `</tbody></table>`;
    $("legenda-cores").innerHTML =
      Object.entries(COR_TAT).filter(([k]) => k !== "desistir").map(([k, c]) => `<span><i style="background:${c}"></i>${TAT[k]}</span>`).join("") +
      `<span style="width:1rem"></span>` +
      Object.entries(COR_DEF).map(([k, c]) => `<span><i style="background:${c}"></i>${DEF[k]}</span>`).join("");
  }

  // ---------------------------------------------------------------- Slide 9: LLM × regras
  function montarLLM() {
    const L = D.llm || [];
    if (!L.length) {
      $("tabela-llm").innerHTML = `<div class="term-note" style="margin:0">Nenhuma execução LLM em <code>resultados/exemplo/llm/</code>.
        Rode <code>uv run python -m flashsale --modo llm</code> e depois <code>slides/gerar_dados.py</code>.</div>`;
      return;
    }
    const linhas = L.slice(0, 8).map((p) => {
      let res;
      if (p.bloqueio) res = `<span class="res-bloq">bloqueada → regras</span>`;
      else if (p.erro) res = `<span class="res-erro">erro → regras</span>`;
      else res = `<span class="res-ok">aceita</span>`;
      const nomes = p.agente === "scalper" ? TAT : DEF;
      return `<tr><td>${p.rodada}</td><td>${p.agente}</td><td>${nomes[p.llm] || "—"}</td><td>${nomes[p.regras] || "—"}</td>
        <td>${res}</td><td style="font-family:var(--font-mono);font-size:0.6rem">${p.tools.join(", ") || "—"}</td></tr>`;
    });
    const aceitas = L.filter((p) => !p.bloqueio && !p.erro).length;
    const diverge = L.filter((p) => p.llm && p.regras && p.llm !== p.regras).length;
    $("tabela-llm").innerHTML = `<div class="mini-titulo">Execução real com Groq (resultados/exemplo/llm): ${aceitas}/${L.length} propostas aceitas · ${diverge} divergiram das regras</div>
      <table class="clean-table tabela-compacta" style="font-size:0.64rem"><thead><tr><th>Decide p/ rodada</th><th>Agente</th><th>Proposta do LLM</th><th>Regras</th><th>Resultado</th><th>Tools</th></tr></thead>
      <tbody>${linhas.join("")}</tbody></table>`;
  }

  montarMatriz();
  montarJustificativas();
  montarReplay();
  montarContrafactuais();
  montarLLM();
})();
