const root = document.getElementById("detailRoot");
const params = new URLSearchParams(window.location.search);
const slug = params.get("slug");

const loadingMessages = [
  "Consultando com o Igor...",
  "A Elizabeth está analisando a sua solicitação...",
];

function renderAnalysis(payload) {
  const container = document.getElementById("aiResult");
  if (!container) return;

  const d = payload.data;
  const origin = payload.source === "cache_sqlite" ? "Cache SQLite" : "API Gemini";

  container.innerHTML = `
    <div class="ai-box">
      <p class="meta"><strong>Origem:</strong> ${origin} &nbsp;|&nbsp; <strong>Modelo:</strong> ${payload.model}</p>
      <p style="margin-top: 8px;">${d.resumo_estrategico}</p>
      <p style="margin-top: 10px;"><strong>Pontos fortes:</strong></p>
      <ul>${(d.pontos_fortes || []).map((i) => `<li>${i}</li>`).join("")}</ul>
      <p><strong>Cuidados:</strong></p>
      <ul>${(d.cuidados || []).map((i) => `<li>${i}</li>`).join("")}</ul>
      <p><strong>Build recomendada:</strong> ${d.build_recomendada}</p>
      <p style="margin-top: 6px;"><strong>Dica de fusão:</strong> ${d.dica_fusao}</p>
    </div>
  `;
}

async function requestAnalysis(refresh = false) {
  const btn = document.getElementById("aiBtn");
  const refreshBtn = document.getElementById("aiRefreshBtn");
  const container = document.getElementById("aiResult");
  const message = loadingMessages[Math.floor(Math.random() * loadingMessages.length)];

  btn.disabled = true;
  refreshBtn.disabled = true;
  btn.textContent = message;
  if (!container.innerHTML.trim() || refresh) {
    container.innerHTML = `<div class="ai-box"><p class="meta">${message}</p></div>`;
  }

  try {
    const url = `/api/ai/analyze/${encodeURIComponent(slug)}${refresh ? "?refresh=1" : ""}`;
    const res = await fetch(url, { method: "POST" });
    const data = await res.json();
    if (!res.ok) {
      container.innerHTML = `<p class="error-msg">${data.error || "Erro ao consultar a Velvet Room."}</p>`;
    } else {
      renderAnalysis(data);
    }
  } catch {
    container.innerHTML = `<p class="error-msg">Falha de conexão com o servidor Python.</p>`;
  } finally {
    btn.disabled = false;
    refreshBtn.disabled = false;
    btn.textContent = "Gerar consulta com a Velvet Room";
  }
}

function buildDetailArt(p) {
  const initial = (p.name || "P").charAt(0).toUpperCase();
  if (p.image_url) {
    return `
      <div class="detail-art">
        <img src="${p.image_url}" alt="${p.name}" onerror="this.style.display='none'; this.nextElementSibling.style.display='flex';">
        <div class="card-placeholder" style="display:none;">
          <strong style="font-size:4rem;">${initial}</strong>
          <span>${p.arcana}</span>
        </div>
      </div>
    `;
  }
  return `
    <div class="detail-art">
      <div class="card-placeholder">
        <strong style="font-size:4rem;">${initial}</strong>
        <span>${p.arcana}</span>
      </div>
    </div>
  `;
}

async function loadDetail() {
  if (!slug) {
    root.innerHTML = `<p class="empty">Persona não especificada.</p>`;
    return;
  }

  const res = await fetch(`/api/personas/${encodeURIComponent(slug)}`);
  if (!res.ok) {
    root.innerHTML = `<p class="empty">Persona não encontrada no banco de dados.</p>`;
    return;
  }

  const p = await res.json();
  document.title = `${p.name} // VELVET FUSION MENU - RELOAD`;

  const createdHtml = p.fusions.created_by.length
    ? p.fusions.created_by
        .map(
          (f) => `
          <div class="fusion-item">
            <a href="/persona?slug=${encodeURIComponent(f.slug_a)}">${f.persona_a}</a>
            +
            <a href="/persona?slug=${encodeURIComponent(f.slug_b)}">${f.persona_b}</a>
            <p class="meta" style="margin-top:4px;">${f.notes}</p>
          </div>
        `
        )
        .join("")
    : `<p class="meta">Nenhuma receita de criação cadastrada ainda.</p>`;

  const usedInHtml = p.fusions.used_in.length
    ? p.fusions.used_in
        .map(
          (f) => `
          <div class="fusion-item">
            + <a href="/persona?slug=${encodeURIComponent(f.partner_slug)}">${f.partner_name}</a>
            → <a href="/persona?slug=${encodeURIComponent(f.result_slug)}">${f.result_name}</a> (${f.result_arcana})
          </div>
        `
        )
        .join("")
    : `<p class="meta">Ainda não usada em receitas cadastradas.</p>`;

  root.innerHTML = `
    <section class="dark-hour-frame">
      <div class="dark-hour-bg"></div>
      <div class="dark-hour-tint"></div>
      <div class="dark-hour-inner">
        <div class="hero-content" style="gap:12px;">
          <span class="dark-hour-badge">00:00 // DARK HOUR &bull; ${p.arcana} &bull; LV ${p.level}</span>
          <h1 class="hero-title" style="font-size:clamp(2rem,4vw,3.1rem);">${p.name}</h1>
          <p class="hero-sub">${p.lore}</p>
        </div>
        ${buildDetailArt(p)}
      </div>
    </section>

    <section class="detail-grid">
      <div>
        <div class="panel panel-slim">
          <h2>Perfil & Atributos</h2>
          <p class="meta"><strong>Fraquezas:</strong> ${p.weakness} &nbsp;|&nbsp; <strong>Resistências:</strong> ${p.resistance}</p>
          <div class="stats-row">
            ${Object.entries(p.stats)
              .map(([k, v]) => `<div class="stat-box"><span>${k}</span><strong>${v}</strong></div>`)
              .join("")}
          </div>
          <h3 style="margin-top:14px;">Skills</h3>
          <div class="skills">
            ${p.skills.map((s) => `<span class="pill">${s}</span>`).join("")}
          </div>
        </div>

        <div class="panel panel-slim">
          <h2>Consulta Estratégica da Velvet Room</h2>
          <div class="hero-actions" style="margin-top:8px;">
            <button id="aiBtn" class="btn btn-primary">Gerar consulta com a Velvet Room</button>
            <button id="aiRefreshBtn" class="btn btn-ghost">Atualizar estratégias S.E.E.S</button>
          </div>
          <div id="aiResult"></div>
        </div>
      </div>

      <div>
        <div class="panel panel-slim">
          <h2>Como fundir ${p.name}</h2>
          ${createdHtml}
        </div>
        <div class="panel panel-slim">
          <h2>Usada para criar</h2>
          ${usedInHtml}
        </div>
      </div>
    </section>
  `;

  document.getElementById("aiBtn").addEventListener("click", () => requestAnalysis(false));
  document.getElementById("aiRefreshBtn").addEventListener("click", () => requestAnalysis(true));

  if (p.saved_analysis) {
    renderAnalysis({
      source: "cache_sqlite",
      model: p.saved_analysis.model,
      data: p.saved_analysis.data,
    });
  } else {
    requestAnalysis(false);
  }
}

const personaStage = document.getElementById("personaStage");
const clockBackdrop = document.getElementById("clockBackdrop");

if (personaStage && clockBackdrop) {
  personaStage.addEventListener("mousemove", (event) => {
    const rect = personaStage.getBoundingClientRect();
    const relX = (event.clientX - rect.left) / rect.width - 0.5;
    const relY = (event.clientY - rect.top) / rect.height - 0.5;
    clockBackdrop.style.transform = `translate(${relX * 22}px, ${relY * 18}px)`;
  });

  personaStage.addEventListener("mouseleave", () => {
    clockBackdrop.style.transform = "translate(0px, 0px)";
  });
}

loadDetail();
