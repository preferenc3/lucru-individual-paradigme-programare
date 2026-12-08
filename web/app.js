/**
 * ============================================================================
 * FRONTEND JAVASCRIPT — RPG ARENA (HUD MINIMAL + INSPECTOR PARADIGME)
 * ============================================================================
 * Acest script comunică prin cereri HTTP/JSON (fetch API) cu serverul Python
 * (`server.py`), randează matricea 2D generată PROCEDURAL și afișează starea
 * obiectelor gestionate OOP (Erou, Inventar, Monștri).
 */

// Constante numerice identice cu cele din `procedural_engine/map_generator.py`
const ZID = 0;
const PODEA = 1;
const LAVA = 2;
const SANCTUAR = 3;
const CUFAR = 4;
const PILON = 5;

// Pictograme vectoriale SVG (fără emoji-uri, pentru claritate vizuală uniformă)
const ICONS = {
  Razboinic: `<svg class="unit-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 2L4 6v6c0 5 3.4 9.7 8 10.8 4.6-1.1 8-5.8 8-10.8V6l-8-4z"/><path d="M12 7v10M9 10h6"/></svg>`,
  Mag: `<svg class="unit-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polygon points="12 2 15 9 22 12 15 15 12 22 9 15 2 12 9 9 12 2"/></svg>`,
  Arcas: `<svg class="unit-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 20L20 4"/><polyline points="13 4 20 4 20 11"/><path d="M6 11c0 4 3 7 7 7"/></svg>`,
  goblin: `<svg class="unit-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14.5 17.5L3 6V3h3l11.5 11.5"/><path d="M13 19l6-6"/><path d="M16 16l4 4"/></svg>`,
  golem: `<svg class="unit-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="5" y="4" width="14" height="16" rx="2"/><line x1="9" y1="9" x2="10" y2="9"/><line x1="14" y1="9" x2="15" y2="9"/><line x1="9" y1="15" x2="15" y2="15"/></svg>`,
  dragon: `<svg class="unit-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 2c2 4 6 5 8 9-3 0-5 2-5 5 0 3-2 6-6 6s-6-3-6-6c0-4 3-7 9-14z"/></svg>`,
  shrine: `<svg class="tile-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 4v16M4 12h16"/></svg>`,
  chest: `<svg class="tile-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="7" width="18" height="13" rx="2"/><path d="M3 12h18M12 10v4"/></svg>`,
  lava: `<svg class="tile-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 3c2 3 5 5 5 9a5 5 0 0 1-10 0c0-3 2-6 5-9z"/></svg>`,
  pillar: `<svg class="tile-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="7" y="3" width="10" height="18" rx="1"/></svg>`
};

// Variabilele de stare ale interfeței client
let currentState = null;      // Ultimul snapshot JSON primit de la backend-ul Python
let abilityMode = false;      // Indică dacă următorul atac folosește abilitatea specială OOP
let activeFilter = "all";     // Filtru activ pentru jurnal ('all', 'OOP', 'PROCEDURAL')
let autoPlayInterval = null;  // Timer-ul pentru modul de simulare automată
let busyRequest = false;      // Previne trimiterea simultană a două cereri suprapuse

// Referințe către elementele DOM principale
const elGrid = document.getElementById("arena-grid");
const elToast = document.getElementById("status-toast");
const elAbilityBtn = document.getElementById("btn-toggle-ability");
const elAutoPlayBtn = document.getElementById("btn-autoplay");
const elSelectClass = document.getElementById("select-class");

/**
 * Afișează un mesaj scurt în bara de stare deasupra tablei de joc.
 */
function setToast(msg, isError = false) {
  elToast.textContent = msg;
  elToast.classList.toggle("is-error", isError);
}

/**
 * Trimite o comandă POST către serverul Python și returnează răspunsul JSON.
 */
async function apiPost(url, body = {}) {
  if (busyRequest) return null;
  busyRequest = true;
  try {
    const res = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    return await res.json();
  } catch (_) {
    setToast("Conexiunea cu serverul Python a fost întreruptă.", true);
    return null;
  } finally {
    busyRequest = false;
  }
}

/**
 * Comută între modul de Atac de Bază și modul Abilitate Specială polimorfică.
 */
function toggleAbilityMode(forceState) {
  abilityMode = typeof forceState === "boolean" ? forceState : !abilityMode;
  elAbilityBtn.setAttribute("aria-pressed", String(abilityMode));
  if (abilityMode && currentState) {
    setToast(`Abilitate [${currentState.erou.nume_abilitate}] pregătită — click pe un inamic în rază!`);
  } else {
    setToast("Mod normal: click pe hartă pentru mișcare sau pe un inamic pentru atac.");
  }
}

/**
 * Oprește bucla de simulare automată.
 */
function stopAutoPlay() {
  if (autoPlayInterval) {
    clearInterval(autoPlayInterval);
    autoPlayInterval = null;
  }
  elAutoPlayBtn.setAttribute("aria-pressed", "false");
  elAutoPlayBtn.textContent = "Auto-Simulare";
}

/**
 * Actualizează panoul din stânga cu datele obiectului `Erou` și `Inventar` (OOP).
 */
function renderHero(erou) {
  // Sincronizăm dropdown-ul din header cu clasa reală a eroului activ
  const mapClasaToSelect = { Mag: "mag", Razboinic: "razboinic", Arcas: "arcas" };
  if (mapClasaToSelect[erou.clasa]) {
    elSelectClass.value = mapClasaToSelect[erou.clasa];
  }

  document.getElementById("hero-avatar").innerHTML = ICONS[erou.clasa] || ICONS.Razboinic;
  document.getElementById("hero-name").textContent = erou.nume;
  document.getElementById("hero-level").textContent = `Niv. ${erou.nivel}`;
  document.getElementById("hero-oop-class").textContent = `class ${erou.clasa}(Erou)`;

  // Calcul procentual pentru barele de HP și Mana
  const hpPct = Math.max(0, Math.min(100, (erou.hp / erou.max_hp) * 100));
  const manaPct = Math.max(0, Math.min(100, (erou.mana / erou.max_mana) * 100));

  document.getElementById("hero-hp-text").textContent = `${erou.hp} / ${erou.max_hp}`;
  document.getElementById("hero-hp-bar").style.width = `${hpPct}%`;

  document.getElementById("hero-mana-text").textContent = `${erou.mana} / ${erou.max_mana}`;
  document.getElementById("hero-mana-bar").style.width = `${manaPct}%`;

  document.getElementById("hero-atk").textContent = erou.atac;
  document.getElementById("hero-arm").textContent = erou.armura;
  document.getElementById("hero-shield").textContent = erou.scut;
  document.getElementById("hero-range").textContent = erou.raza_atac;

  document.getElementById("ability-btn-label").textContent =
    `${erou.nume_abilitate} (${erou.cost_abilitate}M • E)`;

  // Randăm lista de obiecte polimorfice din Inventar
  const invContainer = document.getElementById("inventory-list");
  invContainer.innerHTML = "";
  if (!erou.inventar || erou.inventar.length === 0) {
    invContainer.innerHTML = `<small style="color:#94a3b8">Inventar gol</small>`;
  } else {
    erou.inventar.forEach((item) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "inv-btn";
      btn.disabled = currentState.stare_joc !== "activ";
      btn.title = item.descriere;
      btn.innerHTML = `<span>${item.nume}</span><small>Folosește</small>`;
      btn.addEventListener("click", async () => {
        const rez = await apiPost("/api/use_item", { index: item.index });
        if (rez && rez.succes) {
          renderState(rez.stare);
          setToast(`${item.nume} folosit!`);
        } else if (rez) {
          setToast(rez.mesaj, true);
        }
      });
      invContainer.appendChild(btn);
    });
  }
}

/**
 * Randează matricea 2D a hărții procedurale, unitățile și lista compactă de inamici.
 */
function renderArena(stare) {
  const { harta, erou, monstri, tactic } = stare;
  document.getElementById("turn-counter").textContent = stare.tura;
  document.getElementById("seed-display").textContent = harta.seed;

  // Set pentru verificare O(1) dacă o celulă se află în raza de atac calculată procedural
  const attackRangeSet = new Set(tactic.celule_in_raza_atac.map(([r, c]) => `${r},${c}`));

  // Mapăm pozițiile monștrilor vii
  const aliveMonstersByPos = new Map();
  monstri.forEach((m) => {
    if (m.este_viu) aliveMonstersByPos.set(`${m.pozitie[0]},${m.pozitie[1]}`, m);
  });

  elGrid.innerHTML = "";

  // Parcurgem matricea 11x15 linie cu linie
  for (let r = 0; r < harta.inaltime; r++) {
    for (let c = 0; c < harta.latime; c++) {
      const key = `${r},${c}`;
      const tip = harta.matrice[r][c];
      const cell = document.createElement("button");
      cell.type = "button";
      cell.className = "cell";
      cell.dataset.r = r;
      cell.dataset.c = c;

      const isHero = erou.pozitie[0] === r && erou.pozitie[1] === c;
      const enemy = aliveMonstersByPos.get(key);

      if (tip === ZID) {
        cell.classList.add("cell-wall");
        cell.disabled = true;
      } else if (tip === PILON) {
        cell.classList.add("cell-pillar");
        cell.disabled = true;
        cell.innerHTML = ICONS.pillar;
      } else {
        cell.classList.add("cell-floor");
        if (tip === LAVA) {
          cell.classList.add("cell-lava");
          cell.innerHTML = ICONS.lava;
        } else if (tip === SANCTUAR) {
          cell.classList.add("cell-shrine");
          cell.innerHTML = ICONS.shrine;
        } else if (tip === CUFAR) {
          cell.classList.add("cell-chest");
          cell.innerHTML = ICONS.chest;
        }
        if (attackRangeSet.has(key)) cell.classList.add("cell-in-range");
      }

      // Desenăm eroul sau inamicul deasupra celulei curente
      if (isHero) {
        cell.classList.add("cell-hero");
        const pct = Math.round((erou.hp / erou.max_hp) * 100);
        cell.innerHTML = `${ICONS[erou.clasa] || ICONS.Razboinic}<span class="unit-mini-hp"><span style="width:${pct}%"></span></span>`;
      } else if (enemy) {
        cell.classList.add("cell-enemy");
        if (attackRangeSet.has(key)) cell.classList.add("cell-targetable");
        const pct = Math.round((enemy.hp / enemy.max_hp) * 100);
        cell.innerHTML = `${ICONS[enemy.tip_cod] || ICONS.goblin}<span class="unit-mini-hp"><span style="width:${pct}%"></span></span>`;
        cell.title = `${enemy.nume} • HP ${enemy.hp}/${enemy.max_hp} • Armură ${enemy.armura}`;
      }

      cell.addEventListener("mouseenter", () => handleCellHover(r, c, tip, isHero, enemy));
      cell.addEventListener("click", () => handleCellClick(r, c, tip, isHero, enemy));
      elGrid.appendChild(cell);
    }
  }

  // Randăm lista compactă a inamicilor în coloana stângă
  const strip = document.getElementById("enemies-strip");
  strip.innerHTML = "";
  const vii = monstri.filter((m) => m.este_viu).length;
  document.getElementById("enemies-count-label").textContent = `${vii} activi`;

  monstri.forEach((m) => {
    const key = `${m.pozitie[0]},${m.pozitie[1]}`;
    const inRange = m.este_viu && attackRangeSet.has(key);
    const row = document.createElement("button");
    row.type = "button";
    row.className = `enemy-row ${inRange ? "in-range" : ""} ${!m.este_viu ? "dead" : ""}`;
    row.disabled = !m.este_viu || stare.stare_joc !== "activ";
    row.innerHTML = `
      <span>${m.nume}</span>
      <span class="enemy-hp">${m.este_viu ? `${m.hp} HP` : "Învins"}</span>
    `;
    row.addEventListener("click", () => {
      if (m.este_viu) attackEnemy(m);
    });
    strip.appendChild(row);
  });

  // Afișăm overlay-ul dacă meciul s-a terminat
  const overlay = document.getElementById("game-over-overlay");
  if (stare.stare_joc !== "activ") {
    stopAutoPlay();
    overlay.classList.remove("hidden");
    document.getElementById("game-over-title").textContent =
      stare.stare_joc === "victorie" ? "VICTORIE!" : "ÎNFRÂNGERE";
    document.getElementById("game-over-subtitle").textContent =
      `Scor: ${stare.statistici.scor_tactic} • ${stare.statistici.calificativ}`;
  } else {
    overlay.classList.add("hidden");
  }
}

/**
 * Actualizează panoul din dreapta cu statisticile procedurale și jurnalul filtrat.
 */
function renderInspector(stare) {
  const stats = stare.statistici;
  document.getElementById("count-oop").textContent = stats.apeluri_oop;
  document.getElementById("count-proc").textContent = stats.apeluri_procedurale;

  const total = Math.max(1, stats.apeluri_oop + stats.apeluri_procedurale);
  const oopPct = Math.round((stats.apeluri_oop / total) * 100);
  document.getElementById("bar-oop-ratio").style.width = `${oopPct}%`;
  document.getElementById("bar-proc-ratio").style.width = `${100 - oopPct}%`;

  document.getElementById("stat-dmg-dealt").textContent = stats.damage_provocat;
  document.getElementById("stat-crit").textContent = `${stats.rata_critica_procente}%`;
  document.getElementById("stat-score").textContent = stats.scor_tactic;

  renderLog(stare.jurnal);
}

/**
 * Randează intrările din jurnalul de execuție filtrate după paradigmă.
 */
function renderLog(jurnal) {
  const logBox = document.getElementById("battle-log");
  logBox.innerHTML = "";

  const filtered = jurnal.filter((item) => {
    if (activeFilter === "all") return true;
    return (item.paradigma || "").toUpperCase().includes(activeFilter);
  });

  filtered.forEach((entry) => {
    const isOop = (entry.paradigma || "").startsWith("OOP");
    const div = document.createElement("div");
    div.className = `log-item ${isOop ? "is-oop" : "is-proc"}`;
    div.innerHTML = `
      <div class="log-top">
        <span class="log-tag">${entry.paradigma}</span>
        <span class="log-turn">T${entry.tura}</span>
      </div>
      <div>${entry.mesaj}</div>
    `;
    logBox.appendChild(div);
  });
}

/**
 * Randează complet toată interfața pe baza stării primite de la server.
 */
function renderState(stare) {
  currentState = stare;
  renderHero(stare.erou);
  renderArena(stare);
  renderInspector(stare);
}

/**
 * Previzualizează în timp real drumul A* (calculat procedural pe server) la trecerea cu mouse-ul.
 */
let hoverController = null;
async function handleCellHover(r, c, tip, isHero, enemy) {
  if (!currentState || currentState.stare_joc !== "activ") return;
  if (tip === ZID || tip === PILON || isHero || enemy) {
    clearPreviewDots();
    return;
  }
  if (hoverController) hoverController.abort();
  hoverController = new AbortController();
  try {
    const res = await fetch(`/api/preview_path?r=${r}&c=${c}`, {
      signal: hoverController.signal,
    });
    const data = await res.json();
    clearPreviewDots();
    if (data.succes && data.drum && data.drum.length > 1) {
      data.drum.slice(1).forEach(([pr, pc]) => {
        const cell = elGrid.querySelector(`.cell[data-r="${pr}"][data-c="${pc}"]`);
        if (cell) cell.classList.add("cell-astar-preview");
      });
    }
  } catch (_) {
    // Cererea anterioară de hover a fost anulată normal
  }
}

function clearPreviewDots() {
  elGrid.querySelectorAll(".cell-astar-preview").forEach((el) => {
    el.classList.remove("cell-astar-preview");
  });
}

/**
 * Trimite comanda de atac (de bază sau abilitate specială) către un inamic.
 */
async function attackEnemy(enemy) {
  const rez = await apiPost("/api/attack", {
    monstru_id: enemy.id,
    abilitate: abilityMode,
  });
  if (rez && rez.succes) {
    if (abilityMode) toggleAbilityMode(false);
    renderState(rez.stare);
    setToast(`Țintă lovită: ${enemy.nume}`);
  } else if (rez) {
    setToast(rez.mesaj, true);
  }
}

/**
 * Gestionează click-ul pe o celulă din arenă (atac sau deplasare cu A*).
 */
async function handleCellClick(r, c, tip, isHero, enemy) {
  if (!currentState || currentState.stare_joc !== "activ") return;
  if (isHero || tip === ZID || tip === PILON) return;
  if (enemy) {
    await attackEnemy(enemy);
    return;
  }
  const rez = await apiPost("/api/move", { r, c });
  if (rez && rez.succes) {
    renderState(rez.stare);
  } else if (rez) {
    setToast(rez.mesaj, true);
  }
}

/* ==========================================================================
   ASCULTĂTORI DE EVENIMENTE (BUTOANE + TASTATURĂ)
   ========================================================================== */

// Schimbarea clasei din dropdown pornește imediat o arenă cu eroul ales (fără dezincronizări!)
elSelectClass.addEventListener("change", () => {
  document.getElementById("new-game-form").requestSubmit();
});

document.getElementById("new-game-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  stopAutoPlay();
  const clasa_erou = elSelectClass.value;
  const dificultate = document.getElementById("select-diff").value;

  const rez = await apiPost("/api/new_game", { clasa_erou, dificultate });
  if (rez && rez.succes) {
    toggleAbilityMode(false);
    renderState(rez.stare);
    setToast(`Arenă nouă generată (Seed #${rez.stare.harta.seed}).`);
  }
});

document.getElementById("btn-restart-overlay").addEventListener("click", () => {
  document.getElementById("new-game-form").requestSubmit();
});

elAbilityBtn.addEventListener("click", () => toggleAbilityMode());

document.getElementById("btn-wait").addEventListener("click", async () => {
  const rez = await apiPost("/api/wait");
  if (rez && rez.succes) {
    renderState(rez.stare);
    setToast("Așteptare tactică: +12 Mana și +5 Scut.");
  }
});

// Butonul de Auto-Simulare (execută automat ture A* + OOP până la oprire sau final)
elAutoPlayBtn.addEventListener("click", async () => {
  if (autoPlayInterval) {
    stopAutoPlay();
    return;
  }
  if (!currentState || currentState.stare_joc !== "activ") return;
  elAutoPlayBtn.setAttribute("aria-pressed", "true");
  elAutoPlayBtn.textContent = "Stop Simulare";

  // Execută imediat primul pas, apoi continuă la fiecare 600ms
  const primPas = await apiPost("/api/auto_turn");
  if (primPas && primPas.succes) renderState(primPas.stare);

  autoPlayInterval = setInterval(async () => {
    if (!currentState || currentState.stare_joc !== "activ") {
      stopAutoPlay();
      return;
    }
    const rez = await apiPost("/api/auto_turn");
    if (rez && rez.succes) renderState(rez.stare);
    else stopAutoPlay();
  }, 600);
});

// Filtrele de paradigmă din jurnal (Toate / OOP / Procedural)
document.querySelectorAll(".tab-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
    btn.classList.add("active");
    activeFilter = btn.dataset.filter;
    if (currentState) renderLog(currentState.jurnal);
  });
});

// Fereastra modală Info Paradigme
const archModal = document.getElementById("arch-modal");
document.getElementById("btn-arch-modal").addEventListener("click", () => {
  archModal.classList.remove("hidden");
});
document.getElementById("btn-close-modal").addEventListener("click", () => {
  archModal.classList.add("hidden");
});
archModal.addEventListener("click", (e) => {
  if (e.target === archModal) archModal.classList.add("hidden");
});

// Control rapid din tastatură: WASD / Săgeți pentru mișcare, E pentru Abilitate, R pentru Așteptare
window.addEventListener("keydown", async (e) => {
  if (["INPUT", "SELECT", "TEXTAREA"].includes(document.activeElement.tagName)) return;
  if (e.key === "Escape" && !archModal.classList.contains("hidden")) {
    archModal.classList.add("hidden");
    return;
  }
  if (!currentState || currentState.stare_joc !== "activ") return;

  const [r, c] = currentState.erou.pozitie;
  const moves = {
    ArrowUp: [r - 1, c], w: [r - 1, c], W: [r - 1, c],
    ArrowDown: [r + 1, c], s: [r + 1, c], S: [r + 1, c],
    ArrowLeft: [r, c - 1], a: [r, c - 1], A: [r, c - 1],
    ArrowRight: [r, c + 1], d: [r, c + 1], D: [r, c + 1],
  };

  if (moves[e.key]) {
    e.preventDefault();
    const [tr, tc] = moves[e.key];
    const enemy = currentState.monstri.find(
      (m) => m.este_viu && m.pozitie[0] === tr && m.pozitie[1] === tc
    );
    if (enemy) await attackEnemy(enemy);
    else {
      const rez = await apiPost("/api/move", { r: tr, c: tc });
      if (rez && rez.succes) renderState(rez.stare);
    }
  } else if (e.key === "e" || e.key === "E") {
    toggleAbilityMode();
  } else if (e.key === "r" || e.key === "R") {
    document.getElementById("btn-wait").click();
  }
});

// La deschiderea paginii cerem starea curentă de la serverul Python
(async function init() {
  const res = await fetch("/api/state");
  const data = await res.json();
  if (data && data.succes) renderState(data.stare);
})();
