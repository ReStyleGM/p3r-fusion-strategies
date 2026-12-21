const grid = document.getElementById("personaGrid");
const carouselTrack = document.getElementById("carouselTrack");
const searchInput = document.getElementById("searchInput");
const searchSuggestions = document.getElementById("searchSuggestions");
const paginationWrap = document.getElementById("compendiumPaginationWrap");
const paginationInfo = document.getElementById("paginationInfo");
const paginationBar = document.getElementById("paginationBar");
const PERSONAS_PER_PAGE = 16;
let allPersonas = [];
let currentFiltered = [];
let currentPage = 1;
let activeSuggestionIndex = -1;

const recommendedSlugs = ["orpheus", "jack-frost", "king-frost", "siegfried", "metatron", "messiah"];

function createCardMedia(persona, compact = false) {
  const initial = (persona.name || "P").charAt(0).toUpperCase();
  const heightStyle = compact ? 'style="height:122px;"' : "";
  if (persona.image_url) {
    return `
      <div class="card-media" ${heightStyle}>
        <img src="${persona.image_url}" alt="${persona.name}" loading="lazy" onerror="this.style.display='none'; this.nextElementSibling.style.display='flex';">
        <div class="card-placeholder" style="display:none;">
          <strong>${initial}</strong>
          <span>${persona.arcana}</span>
        </div>
      </div>
    `;
  }
  return `
    <div class="card-media" ${heightStyle}>
      <div class="card-placeholder">
        <strong>${initial}</strong>
        <span>${persona.arcana}</span>
      </div>
    </div>
  `;
}

function renderCarousel(personas) {
  const picks = personas.filter((p) => recommendedSlugs.includes(p.slug));
  const list = picks.length ? picks : personas.slice(0, 6);
  carouselTrack.innerHTML = list
    .map(
      (p) => `
      <article class="carousel-card">
        ${createCardMedia(p, true)}
        <div class="card-top">
          <span class="arcana">${p.arcana}</span>
          <span class="level-badge">LV ${p.level}</span>
        </div>
        <h3>${p.name}</h3>
        <p class="card-desc">${p.lore}</p>
        <a class="btn btn-primary" style="margin-top:auto;" href="/persona?slug=${encodeURIComponent(p.slug)}">Mostrar mais</a>
      </article>
    `
    )
    .join("");
}

function buildPageList(page, totalPages) {
  if (totalPages <= 7) {
    return Array.from({ length: totalPages }, (_, i) => i + 1);
  }
  const pages = [1];
  if (page > 3) pages.push("...");
  const start = Math.max(2, page - 1);
  const end = Math.min(totalPages - 1, page + 1);
  for (let i = start; i <= end; i++) pages.push(i);
  if (page < totalPages - 2) pages.push("...");
  pages.push(totalPages);
  return pages;
}

function renderPagination(totalItems, page, totalPages) {
  if (!paginationWrap || !paginationBar || !paginationInfo) return;
  if (totalItems === 0 || totalPages <= 1) {
    if (totalItems > 0) {
      paginationInfo.textContent = `Mostrando ${totalItems} Persona${totalItems === 1 ? "" : "s"}`;
      paginationBar.innerHTML = "";
      paginationWrap.hidden = false;
    } else {
      paginationWrap.hidden = true;
    }
    return;
  }

  const startItem = (page - 1) * PERSONAS_PER_PAGE + 1;
  const endItem = Math.min(page * PERSONAS_PER_PAGE, totalItems);
  paginationInfo.textContent = `Mostrando ${startItem}–${endItem} de ${totalItems} Personas`;

  const items = buildPageList(page, totalPages);
  const prevBtn = `<button class="page-btn" data-page="${page - 1}" ${page <= 1 ? "disabled" : ""} aria-label="Página anterior">‹</button>`;
  const nextBtn = `<button class="page-btn" data-page="${page + 1}" ${page >= totalPages ? "disabled" : ""} aria-label="Próxima página">›</button>`;
  const midBtns = items
    .map((item) =>
      item === "..."
        ? `<span class="page-ellipsis" aria-hidden="true">…</span>`
        : `<button class="page-btn ${item === page ? "is-active" : ""}" data-page="${item}" aria-label="Página ${item}" ${item === page ? 'aria-current="page"' : ""}>${item}</button>`
    )
    .join("");

  paginationBar.innerHTML = `${prevBtn}${midBtns}${nextBtn}`;
  paginationWrap.hidden = false;
}

function renderCurrentPage(scrollToGrid = false) {
  const total = currentFiltered.length;
  if (!total) {
    grid.innerHTML = `<p class="empty">Nenhuma Persona encontrada para essa busca.</p>`;
    if (paginationWrap) paginationWrap.hidden = true;
    return;
  }

  const totalPages = Math.max(1, Math.ceil(total / PERSONAS_PER_PAGE));
  currentPage = Math.min(Math.max(1, currentPage), totalPages);
  const startIdx = (currentPage - 1) * PERSONAS_PER_PAGE;
  const slice = currentFiltered.slice(startIdx, startIdx + PERSONAS_PER_PAGE);

  grid.innerHTML = slice
    .map(
      (p) => `
      <article class="card">
        ${createCardMedia(p)}
        <div class="card-top">
          <span class="arcana">${p.arcana}</span>
          <span class="level-badge">LV ${p.level}</span>
        </div>
        <h3>${p.name}</h3>
        <p class="card-desc">${p.lore}</p>
        <div class="skills">
          ${p.skills.slice(0, 3).map((s) => `<span class="pill">${s}</span>`).join("")}
        </div>
        <a class="btn btn-primary" style="margin-top:auto;" href="/persona?slug=${encodeURIComponent(p.slug)}">Mostrar mais</a>
      </article>
    `
    )
    .join("");

  renderPagination(total, currentPage, totalPages);

  if (scrollToGrid) {
    const compendiumSection = document.getElementById("compendium");
    if (compendiumSection) {
      compendiumSection.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  }
}

function renderCards(personas) {
  currentFiltered = personas;
  currentPage = 1;
  renderCurrentPage(false);
}

if (paginationBar) {
  paginationBar.addEventListener("click", (event) => {
    const btn = event.target.closest(".page-btn[data-page]");
    if (!btn || btn.disabled) return;
    const targetPage = Number(btn.dataset.page);
    if (!Number.isFinite(targetPage) || targetPage === currentPage) return;
    currentPage = targetPage;
    renderCurrentPage(true);
  });
}

async function loadPersonas(query = "", updateCarousel = false) {
  const url = query
    ? `/api/personas?q=${encodeURIComponent(query)}`
    : "/api/personas";
  const res = await fetch(url);
  const data = await res.json();
  if (!query) allPersonas = data;
  renderCards(data);
  if (updateCarousel) renderCarousel(data);
}

function escapeHtml(text) {
  return String(text || "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function hideSuggestions() {
  if (!searchSuggestions) return;
  searchSuggestions.hidden = true;
  searchSuggestions.innerHTML = "";
  activeSuggestionIndex = -1;
  searchInput.setAttribute("aria-expanded", "false");
}

function renderSuggestions(rawQuery) {
  if (!searchSuggestions) return;
  const q = rawQuery.trim().toLowerCase();
  if (!q) {
    hideSuggestions();
    return;
  }

  const matches = allPersonas
    .filter((p) => {
      const hay = [
        p.name,
        p.arcana,
        p.weakness,
        p.resistance,
        ...(p.skills || []),
      ]
        .join(" ")
        .toLowerCase();
      return hay.includes(q);
    })
    .sort((a, b) => {
      const aStarts = a.name.toLowerCase().startsWith(q) ? 0 : 1;
      const bStarts = b.name.toLowerCase().startsWith(q) ? 0 : 1;
      if (aStarts !== bStarts) return aStarts - bStarts;
      const aName = a.name.toLowerCase().includes(q) ? 0 : 1;
      const bName = b.name.toLowerCase().includes(q) ? 0 : 1;
      if (aName !== bName) return aName - bName;
      return a.level - b.level;
    })
    .slice(0, 6);

  if (!matches.length) {
    searchSuggestions.innerHTML = `<div class="search-suggestion-empty">Nenhuma Persona encontrada para "${escapeHtml(rawQuery.trim())}".</div>`;
    searchSuggestions.hidden = false;
    activeSuggestionIndex = -1;
    searchInput.setAttribute("aria-expanded", "true");
    return;
  }

  searchSuggestions.innerHTML = matches
    .map((p) => {
      const initial = escapeHtml((p.name || "P").charAt(0).toUpperCase());
      const thumb = p.image_url
        ? `<img src="${escapeHtml(p.image_url)}" alt="${escapeHtml(p.name)}" loading="lazy">`
        : `<strong style="color:var(--cyan);font-size:1.1rem;">${initial}</strong>`;
      return `
        <a class="search-suggestion-item" role="option" href="/persona?slug=${encodeURIComponent(p.slug)}">
          <div class="search-suggestion-thumb">${thumb}</div>
          <div class="search-suggestion-info">
            <strong>${escapeHtml(p.name)}</strong>
            <span>${escapeHtml(p.arcana)}</span>
          </div>
          <span class="level-badge">LV ${p.level}</span>
        </a>
      `;
    })
    .join("");

  activeSuggestionIndex = -1;
  searchSuggestions.hidden = false;
  searchInput.setAttribute("aria-expanded", "true");
}

function updateActiveSuggestion(items) {
  items.forEach((el, idx) => {
    el.classList.toggle("is-active", idx === activeSuggestionIndex);
  });
}

let timer;
searchInput.addEventListener("input", () => {
  renderSuggestions(searchInput.value);
  clearTimeout(timer);
  timer = setTimeout(() => {
    loadPersonas(searchInput.value.trim(), false);
  }, 180);
});

searchInput.addEventListener("focus", () => {
  if (searchInput.value.trim()) renderSuggestions(searchInput.value);
});

searchInput.addEventListener("keydown", (event) => {
  if (!searchSuggestions || searchSuggestions.hidden) return;
  const items = Array.from(searchSuggestions.querySelectorAll(".search-suggestion-item"));
  if (!items.length) return;

  if (event.key === "ArrowDown") {
    event.preventDefault();
    activeSuggestionIndex = (activeSuggestionIndex + 1) % items.length;
    updateActiveSuggestion(items);
  } else if (event.key === "ArrowUp") {
    event.preventDefault();
    activeSuggestionIndex = (activeSuggestionIndex - 1 + items.length) % items.length;
    updateActiveSuggestion(items);
  } else if (event.key === "Enter" && activeSuggestionIndex >= 0) {
    event.preventDefault();
    items[activeSuggestionIndex].click();
  } else if (event.key === "Escape") {
    hideSuggestions();
  }
});

document.addEventListener("click", (event) => {
  if (!searchInput.closest(".nav-search")?.contains(event.target)) {
    hideSuggestions();
  }
});

document.getElementById("prevCarousel").addEventListener("click", () => {
  carouselTrack.scrollBy({ left: -280, behavior: "smooth" });
});

document.getElementById("nextCarousel").addEventListener("click", () => {
  carouselTrack.scrollBy({ left: 280, behavior: "smooth" });
});

const heroShell = document.getElementById("heroShell");
const canvas = document.getElementById("waterCanvas");
const ctx = canvas.getContext("2d");
const ripples = [];
let lastSpawn = 0;

function resizeCanvas() {
  canvas.width = heroShell.offsetWidth;
  canvas.height = heroShell.offsetHeight;
}

window.addEventListener("resize", resizeCanvas);
resizeCanvas();

heroShell.addEventListener("mousemove", (event) => {
  const now = performance.now();
  if (now - lastSpawn < 55) return;
  lastSpawn = now;
  const rect = heroShell.getBoundingClientRect();
  ripples.push({
    x: event.clientX - rect.left,
    y: event.clientY - rect.top,
    radius: 8,
    alpha: 0.52,
    speed: 2.1,
  });
});

function animateRipples() {
  ctx.clearRect(0, 0, canvas.width, canvas.height);

  for (let i = ripples.length - 1; i >= 0; i--) {
    const r = ripples[i];
    r.radius += r.speed;
    r.alpha -= 0.008;

    if (r.alpha <= 0) {
      ripples.splice(i, 1);
      continue;
    }

    const grad = ctx.createRadialGradient(r.x, r.y, r.radius * 0.65, r.x, r.y, r.radius);
    grad.addColorStop(0, "rgba(36, 213, 255, 0)");
    grad.addColorStop(0.75, `rgba(110, 232, 255, ${r.alpha * 0.35})`);
    grad.addColorStop(1, "rgba(36, 213, 255, 0)");

    ctx.beginPath();
    ctx.arc(r.x, r.y, r.radius, 0, Math.PI * 2);
    ctx.fillStyle = grad;
    ctx.fill();

    ctx.beginPath();
    ctx.arc(r.x, r.y, r.radius, 0, Math.PI * 2);
    ctx.strokeStyle = `rgba(180, 245, 255, ${r.alpha * 0.65})`;
    ctx.lineWidth = 1.6;
    ctx.stroke();
  }

  requestAnimationFrame(animateRipples);
}

const tarotCard = document.getElementById("tarotCard");
const tarotGlare = document.getElementById("tarotGlare");

tarotCard.addEventListener("mousemove", (event) => {
  const rect = tarotCard.getBoundingClientRect();
  const x = event.clientX - rect.left;
  const y = event.clientY - rect.top;
  const centerX = rect.width / 2;
  const centerY = rect.height / 2;
  const rotateY = ((x - centerX) / centerX) * 18;
  const rotateX = -((y - centerY) / centerY) * 18;

  tarotCard.style.transform = `rotateX(${rotateX}deg) rotateY(${rotateY}deg) scale(1.04)`;
  tarotGlare.style.background = `radial-gradient(circle at ${(x / rect.width) * 100}% ${(y / rect.height) * 100}%, rgba(160, 240, 255, 0.42), transparent 62%)`;
});

tarotCard.addEventListener("mouseleave", () => {
  tarotCard.style.transform = "rotateX(0deg) rotateY(0deg) scale(1)";
});

const calendarShell = document.getElementById("calendarShell");
const philemonLayer = document.getElementById("philemonLayer");
const BUTTERFLY_COOLDOWN_MS = 10000;
let lastButterflyTime = -BUTTERFLY_COOLDOWN_MS;

function spawnSparkleTrail(originX, originY, driftX, driftY) {
  if (!philemonLayer) return;
  const count = 9;
  for (let i = 0; i < count; i++) {
    const delay = i * 115;
    setTimeout(() => {
      if (!philemonLayer) return;
      const progress = i / count;
      const sp = document.createElement("span");
      sp.className = "philemon-sparkle";
      const jitterX = (Math.random() - 0.5) * 26;
      const jitterY = (Math.random() - 0.5) * 22;
      sp.style.left = `${originX + driftX * progress * 0.72 + jitterX}px`;
      sp.style.top = `${originY + driftY * progress * 0.72 + jitterY}px`;
      sp.style.setProperty("--sp-size", `${3 + Math.random() * 5}px`);
      sp.style.setProperty("--sp-dx", `${(Math.random() - 0.6) * 32}px`);
      sp.style.setProperty("--sp-dy", `${8 + Math.random() * 26}px`);
      sp.style.setProperty("--sp-dur", `${0.85 + Math.random() * 0.65}s`);
      philemonLayer.appendChild(sp);
      setTimeout(() => sp.remove(), 1600);
    }, delay);
  }
}

function spawnPhilemonButterfly(clientX, clientY) {
  if (!calendarShell || !philemonLayer) return;
  if (philemonLayer.querySelectorAll(".philemon-butterfly").length >= 6) return;

  const rect = calendarShell.getBoundingClientRect();
  const x = clientX - rect.left;
  const y = clientY - rect.top;
  const driftX = 95 + Math.random() * 110;
  const driftY = -(85 + Math.random() * 95);
  const startRot = -18 + Math.random() * 16;

  const butterfly = document.createElement("div");
  butterfly.className = "philemon-butterfly";
  butterfly.style.left = `${x}px`;
  butterfly.style.top = `${y}px`;
  butterfly.style.width = `${44 + Math.random() * 22}px`;
  butterfly.style.setProperty("--drift-x", `${driftX}px`);
  butterfly.style.setProperty("--drift-y", `${driftY}px`);
  butterfly.style.setProperty("--start-rot", `${startRot}deg`);

  const img = document.createElement("img");
  img.src = "/images/philemon-butterfly.png";
  img.alt = "";
  butterfly.appendChild(img);

  philemonLayer.appendChild(butterfly);
  spawnSparkleTrail(x, y, driftX, driftY);

  setTimeout(() => butterfly.remove(), 2500);
}

if (calendarShell && philemonLayer) {
  const maybeSpawnButterfly = (event) => {
    const now = performance.now();
    if (now - lastButterflyTime < BUTTERFLY_COOLDOWN_MS) return;
    lastButterflyTime = now;
    spawnPhilemonButterfly(event.clientX, event.clientY);
  };

  calendarShell.addEventListener("mouseenter", maybeSpawnButterfly);
  calendarShell.addEventListener("mousemove", maybeSpawnButterfly);
}

animateRipples();
loadPersonas("", true);
