/* ==========================================================================
   統計学アトラス (Statistics Atlas) — Application Logic & Visitor Counter
   ========================================================================== */

(function () {
  "use strict";

  const DATA = window.STATS_ATLAS_DATA;
  const CHARTS = window.STATS_ATLAS_CHARTS;

  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));

  // Visitor Counter Config (Abacus API with daily browser dedup & graceful fallback)
  const VISITOR_API_BASE = "https://abacus.jasoncameron.dev";
  const VISITOR_NAMESPACE = "statistics-atlas-pg-darksan";
  const VISITOR_KEY = "visitors";
  const VISITOR_DAY_STORAGE = "stats-atlas.visitor-day.v1";
  const VISITOR_LAST_COUNT_STORAGE = "stats-atlas.visitor-last.v1";
  const PERSONAL_VISIT_STORAGE = "stats-atlas.personal-visits.v1";
  const SESSION_VISIT_FLAG = "stats-atlas.session-counted.v1";
  const THEME_STORAGE = "stats-atlas.theme.v1";

  // Keep redraw callbacks so theme switch & resize smoothly repaint all charts
  const redrawRegistry = [];

  function registerRedraw(fn) {
    redrawRegistry.push(fn);
  }

  function redrawAllCharts() {
    for (const fn of redrawRegistry) {
      try {
        fn();
      } catch (_) {
        // ignore hidden canvas sizing edge cases
      }
    }
  }

  function escapeHtml(str) {
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  /* ------------------------------------------------------------------------
     1. Theme Switcher (Light / Dark)
     ------------------------------------------------------------------------ */
  function initTheme() {
    const btn = $("#theme-toggle-btn");
    const label = $("#theme-toggle-text");
    let saved = null;
    try {
      saved = window.localStorage.getItem(THEME_STORAGE);
    } catch (_) {
      saved = null;
    }
    const prefersDark =
      window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches;
    const initial = saved || (prefersDark ? "dark" : "light");

    function apply(theme) {
      document.documentElement.setAttribute("data-theme", theme);
      if (label) label.textContent = theme === "dark" ? "明色" : "暗色";
      try {
        window.localStorage.setItem(THEME_STORAGE, theme);
      } catch (_) {}
      window.requestAnimationFrame(redrawAllCharts);
    }

    apply(initial);

    if (btn) {
      btn.addEventListener("click", () => {
        const cur = document.documentElement.getAttribute("data-theme");
        apply(cur === "dark" ? "light" : "dark");
      });
    }
  }

  /* ------------------------------------------------------------------------
     2. Reading Progress, Active Nav, Mobile Drawer & Back-to-Top
     ------------------------------------------------------------------------ */
  function initNavigation() {
    const progressEl = $("#reading-progress");
    const backTopBtn = $("#back-to-top-btn");
    const menuBtn = $("#mobile-menu-btn");
    const drawer = $("#mobile-nav-drawer");
    const navLinks = $$(".main-nav .nav-link");
    const sections = navLinks
      .map((a) => $(a.getAttribute("href")))
      .filter(Boolean);

    function onScroll() {
      const scrollY = window.scrollY;
      const docH = document.documentElement.scrollHeight - window.innerHeight;
      if (progressEl && docH > 0) {
        progressEl.style.width = Math.min(100, (scrollY / docH) * 100) + "%";
      }
      if (backTopBtn) {
        backTopBtn.classList.toggle("visible", scrollY > 460);
      }

      let activeId = "";
      for (const sec of sections) {
        const rect = sec.getBoundingClientRect();
        if (rect.top <= 140) activeId = "#" + sec.id;
      }
      navLinks.forEach((a) => {
        a.classList.toggle("active", a.getAttribute("href") === activeId);
      });
    }

    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();

    if (backTopBtn) {
      backTopBtn.addEventListener("click", () => {
        window.scrollTo({ top: 0, behavior: "smooth" });
      });
    }

    if (menuBtn && drawer) {
      menuBtn.addEventListener("click", () => {
        const open = drawer.classList.toggle("open");
        menuBtn.setAttribute("aria-expanded", String(open));
      });
      $$("a", drawer).forEach((a) => {
        a.addEventListener("click", () => {
          drawer.classList.remove("open");
          menuBtn.setAttribute("aria-expanded", "false");
        });
      });
    }

    // Resize debounce for crisp canvases
    let resizeTimer = null;
    window.addEventListener("resize", () => {
      window.clearTimeout(resizeTimer);
      resizeTimer = window.setTimeout(redrawAllCharts, 110);
    });
  }

  /* ------------------------------------------------------------------------
     3. Hero Interactive Normal Distribution
     ------------------------------------------------------------------------ */
  function initHeroNormal() {
    const canvas = $("#hero-normal-canvas");
    const muSlider = $("#hero-mu-slider");
    const sigmaSlider = $("#hero-sigma-slider");
    const muVal = $("#hero-mu-val");
    const sigmaVal = $("#hero-sigma-val");
    const formulaReadout = $("#hero-formula-readout");
    if (!canvas || !muSlider || !sigmaSlider) return;

    function render() {
      const mu = parseFloat(muSlider.value);
      const sigma = parseFloat(sigmaSlider.value);
      muVal.textContent = mu.toFixed(1);
      sigmaVal.textContent = sigma.toFixed(1);
      formulaReadout.textContent = `N(${mu.toFixed(1)}, ${sigma.toFixed(1)}²)`;
      CHARTS.drawHeroNormal(canvas, mu, sigma);
    }

    muSlider.addEventListener("input", render);
    sigmaSlider.addEventListener("input", render);
    registerRedraw(render);
    render();
  }

  /* ------------------------------------------------------------------------
     4. Chapter 2: Mean vs Median Outlier Demo & Z-Score Calculator
     ------------------------------------------------------------------------ */
  function initDescriptiveDemos() {
    const canvas = $("#outlier-demo-canvas");
    const slider = $("#outlier-income-slider");
    const valEl = $("#outlier-income-val");
    const meanEl = $("#outlier-mean-val");
    const medEl = $("#outlier-median-val");
    const gapEl = $("#outlier-gap-val");
    const baseIncomes = [320, 360, 390, 410, 440, 460, 490, 520, 560];

    if (canvas && slider) {
      function renderOutlier() {
        const extra = parseFloat(slider.value);
        valEl.textContent = extra.toLocaleString("ja-JP") + "万円";
        const stats = CHARTS.drawOutlierDemo(canvas, baseIncomes, extra);
        meanEl.textContent = Math.round(stats.mean).toLocaleString("ja-JP") + "万円";
        medEl.textContent = Math.round(stats.median).toLocaleString("ja-JP") + "万円";
        const gap = Math.round(stats.mean - stats.median);
        gapEl.textContent = (gap >= 0 ? "+" : "") + gap.toLocaleString("ja-JP") + "万円";
      }

      slider.addEventListener("input", renderOutlier);
      $$("[data-outlier-preset]").forEach((btn) => {
        btn.addEventListener("click", () => {
          slider.value = btn.getAttribute("data-outlier-preset");
          renderOutlier();
        });
      });
      registerRedraw(renderOutlier);
      renderOutlier();
    }

    // Z-score & T-score calculator
    const xInp = $("#z-score-x");
    const mInp = $("#z-score-mean");
    const sInp = $("#z-score-sd");
    const outZ = $("#z-out-z");
    const outT = $("#z-out-t");
    const outTop = $("#z-out-top");

    if (xInp && mInp && sInp) {
      function calcZ() {
        const x = parseFloat(xInp.value);
        const m = parseFloat(mInp.value);
        const s = parseFloat(sInp.value);
        if (!Number.isFinite(x) || !Number.isFinite(m) || !Number.isFinite(s) || s <= 0) {
          outZ.textContent = "—";
          outT.textContent = "—";
          outTop.textContent = "—";
          return;
        }
        const z = (x - m) / s;
        const t = 50 + 10 * z;
        const topPct = (1 - CHARTS.normalCdf(z, 0, 1)) * 100;
        outZ.textContent = (z >= 0 ? "+" : "") + z.toFixed(2);
        outT.textContent = t.toFixed(1);
        outTop.textContent = topPct < 0.1 ? "< 0.1%" : topPct.toFixed(1) + "%";
      }
      [xInp, mInp, sInp].forEach((el) => el.addEventListener("input", calcZ));
      calcZ();
    }
  }

  /* ------------------------------------------------------------------------
     5. Chapter 3: 6 Major Distributions Explorer & Bayes' Theorem Simulator
     ------------------------------------------------------------------------ */
  function initProbabilitySection() {
    const canvas = $("#dist-explorer-canvas");
    const tabBtns = $$("#dist-tab-bar .tab-btn");
    const slidersWrap = $("#dist-sliders-container");
    const typeBadge = $("#dist-type-badge");
    const enName = $("#dist-en-name");
    const nameEl = $("#dist-name");
    const summaryEl = $("#dist-summary");
    const formulaEl = $("#dist-formula");
    const useCasesEl = $("#dist-usecases");
    const keyPointEl = $("#dist-keypoint");

    let currentKey = "normal";
    const paramState = {};
    for (const [k, def] of Object.entries(DATA.DISTRIBUTIONS)) {
      paramState[k] = {};
      def.params.forEach((p) => {
        paramState[k][p.key] = p.default;
      });
    }

    function drawCurrentDist() {
      if (!canvas) return;
      CHARTS.drawDistributionChart(canvas, currentKey, paramState[currentKey]);
    }

    function selectDist(key) {
      currentKey = key;
      const def = DATA.DISTRIBUTIONS[key];
      tabBtns.forEach((b) => {
        const active = b.getAttribute("data-dist") === key;
        b.classList.toggle("active", active);
        b.setAttribute("aria-selected", String(active));
      });
      typeBadge.textContent = def.type;
      enName.textContent = def.en;
      nameEl.textContent = def.name;
      summaryEl.textContent = def.summary;
      formulaEl.textContent = def.formula;
      useCasesEl.innerHTML = def.useCases.map((u) => `<li>${escapeHtml(u)}</li>`).join("");
      keyPointEl.innerHTML = `<strong>ポイント：</strong>${escapeHtml(def.keyPoint)}`;

      slidersWrap.innerHTML = def.params
        .map((p) => {
          const val = paramState[key][p.key];
          return `
            <div class="control-group">
              <label class="control-label" for="dist-p-${p.key}">
                <span>${escapeHtml(p.label)}</span>
                <span class="control-value" id="dist-v-${p.key}">${val}</span>
              </label>
              <input type="range" id="dist-p-${p.key}" min="${p.min}" max="${p.max}" step="${p.step}" value="${val}" />
            </div>`;
        })
        .join("");

      def.params.forEach((p) => {
        const inp = $(`#dist-p-${p.key}`, slidersWrap);
        const valOut = $(`#dist-v-${p.key}`, slidersWrap);
        inp.addEventListener("input", () => {
          const v = parseFloat(inp.value);
          paramState[key][p.key] = v;
          valOut.textContent = String(v);
          drawCurrentDist();
        });
      });

      drawCurrentDist();
    }

    tabBtns.forEach((btn) => {
      btn.addEventListener("click", () => selectDist(btn.getAttribute("data-dist")));
    });
    registerRedraw(drawCurrentDist);
    selectDist("normal");

    // Bayes' Theorem Simulator
    const prevEl = $("#bayes-prev");
    const sensEl = $("#bayes-sens");
    const specEl = $("#bayes-spec");
    const prevVal = $("#bayes-prev-val");
    const sensVal = $("#bayes-sens-val");
    const specVal = $("#bayes-spec-val");
    const postVal = $("#bayes-post-val");
    const countsVal = $("#bayes-counts-val");
    const explainEl = $("#bayes-explain");

    if (prevEl && sensEl && specEl) {
      function calcBayes() {
        const prev = parseFloat(prevEl.value) / 100;
        const sens = parseFloat(sensEl.value) / 100;
        const spec = parseFloat(specEl.value) / 100;
        prevVal.textContent = (prev * 100).toFixed(1) + "%";
        sensVal.textContent = (sens * 100).toFixed(1) + "%";
        specVal.textContent = (spec * 100).toFixed(1) + "%";

        const tpRate = prev * sens;
        const fpRate = (1 - prev) * (1 - spec);
        const posterior = tpRate + fpRate > 0 ? tpRate / (tpRate + fpRate) : 0;

        const tp10k = Math.round(tpRate * 10000);
        const fp10k = Math.round(fpRate * 10000);

        postVal.textContent = (posterior * 100).toFixed(1) + "%";
        countsVal.textContent = `${tp10k} / ${fp10k}人`;
        explainEl.textContent =
          posterior < 0.5
            ? `1万人中、真の陽性は約${tp10k}人。健康なのに陽性になる偽陽性が約${fp10k}人出るため、陽性でも本当に病気の確率は ${(posterior * 100).toFixed(1)}% にとどまる`
            : `有病率や特異度が高いため、陽性時の真の罹患率は ${(posterior * 100).toFixed(1)}%（真陽性${tp10k}人 vs 偽陽性${fp10k}人）と高い`;
      }
      [prevEl, sensEl, specEl].forEach((el) => el.addEventListener("input", calcBayes));
      calcBayes();
    }
  }

  /* ------------------------------------------------------------------------
     6. Chapter 4: 95% Confidence Interval Simulator & Tests Table
     ------------------------------------------------------------------------ */
  function initInferenceSection() {
    const tbody = $("#tests-table-body");
    if (tbody) {
      tbody.innerHTML = DATA.TESTS_TABLE.map(
        (t) => `
          <tr>
            <td><strong>${escapeHtml(t.name)}</strong></td>
            <td>${escapeHtml(t.target)}</td>
            <td>${escapeHtml(t.dataType)}</td>
            <td>${escapeHtml(t.example)}</td>
            <td>${escapeHtml(t.alt)}</td>
          </tr>`
      ).join("");
    }

    const canvas = $("#ci-sim-canvas");
    const resampleBtn = $("#ci-resample-btn");
    const levelBtn = $("#ci-level-toggle");
    const hitCountEl = $("#ci-hit-count");
    const cumRateEl = $("#ci-cum-rate");
    const cumTrialsEl = $("#ci-cum-trials");
    if (!canvas) return;

    const TRUE_MEAN = 50;
    const TRUE_SD = 12;
    const SAMPLE_N = 25;
    const LEVELS = [
      { pct: 95, z: 1.96 },
      { pct: 90, z: 1.645 },
      { pct: 99, z: 2.576 }
    ];
    let levelIdx = 0;
    let intervals = [];
    let totalTrials = 0;
    let totalHits = 0;

    function runSimulation() {
      const cfg = LEVELS[levelIdx];
      const se = TRUE_SD / Math.sqrt(SAMPLE_N);
      const margin = cfg.z * se;
      intervals = [];
      let hits = 0;
      for (let i = 0; i < 20; i++) {
        let sum = 0;
        for (let j = 0; j < SAMPLE_N; j++) {
          sum += TRUE_MEAN + CHARTS.randNormal() * TRUE_SD;
        }
        const m = sum / SAMPLE_N;
        const low = m - margin;
        const high = m + margin;
        const ok = low <= TRUE_MEAN && high >= TRUE_MEAN;
        if (ok) hits++;
        intervals.push({ mean: m, low, high, hits: ok });
      }
      totalTrials += 20;
      totalHits += hits;

      hitCountEl.textContent = `${hits} / 20`;
      cumRateEl.textContent = ((totalHits / totalTrials) * 100).toFixed(1) + "%";
      cumTrialsEl.textContent = totalTrials.toLocaleString("ja-JP");
      CHARTS.drawConfidenceIntervals(canvas, intervals, TRUE_MEAN);
    }

    if (resampleBtn) resampleBtn.addEventListener("click", runSimulation);
    if (levelBtn) {
      levelBtn.addEventListener("click", () => {
        levelIdx = (levelIdx + 1) % LEVELS.length;
        const nextPct = LEVELS[levelIdx].pct;
        levelBtn.textContent = `信頼水準：${nextPct}%（クリックで切替）`;
        totalTrials = 0;
        totalHits = 0;
        runSimulation();
      });
    }

    registerRedraw(() => {
      if (intervals.length) CHARTS.drawConfidenceIntervals(canvas, intervals, TRUE_MEAN);
    });
    runSimulation();
  }

  /* ------------------------------------------------------------------------
     7. Chapter 6: Interactive Statistics Lab (4 Tools)
     ------------------------------------------------------------------------ */
  function initLabSection() {
    const tabBtns = $$("#lab-tab-bar .tab-btn");
    const views = {
      clt: $("#lab-view-clt"),
      scatter: $("#lab-view-scatter"),
      abtest: $("#lab-view-abtest"),
      calc: $("#lab-view-calc")
    };

    // --- Lab 1: CLT Simulator ---
    const cltCanvas = $("#clt-canvas");
    const cltPopSel = $("#clt-pop-select");
    const cltNSlider = $("#clt-n-slider");
    const cltNVal = $("#clt-n-val");
    const cltOutTrials = $("#clt-out-trials");
    const cltOutMean = $("#clt-out-mean");
    const cltOutSd = $("#clt-out-sd");
    let cltMeans = [];

    function renderClt() {
      if (!cltCanvas || views.clt.hidden) return;
      const pop = cltPopSel.value;
      const n = parseInt(cltNSlider.value, 10);
      const meta = CHARTS.getPopulationMeta(pop);
      const theoSe = meta.sd / Math.sqrt(n);
      cltNVal.textContent = `n = ${n}`;
      cltOutTrials.textContent = cltMeans.length.toLocaleString("ja-JP");
      if (cltMeans.length > 0) {
        const st = CHARTS.computeDescriptiveStats(cltMeans);
        cltOutMean.textContent = `${st.mean.toFixed(2)} (理論 ${meta.mu.toFixed(2)})`;
        cltOutSd.textContent = `${st.sampleSd.toFixed(2)} (理論 ${theoSe.toFixed(2)})`;
      } else {
        cltOutMean.textContent = `— (理論 ${meta.mu.toFixed(2)})`;
        cltOutSd.textContent = `— (理論 ${theoSe.toFixed(2)})`;
      }
      CHARTS.drawCltHistogram(cltCanvas, cltMeans, pop, n);
    }

    function drawCltSamples(count) {
      const pop = cltPopSel.value;
      const n = parseInt(cltNSlider.value, 10);
      for (let i = 0; i < count; i++) {
        let s = 0;
        for (let j = 0; j < n; j++) s += CHARTS.sampleFromPopulation(pop);
        cltMeans.push(s / n);
      }
      if (cltMeans.length > 15000) cltMeans = cltMeans.slice(-15000);
      renderClt();
    }

    $("#clt-draw-100")?.addEventListener("click", () => drawCltSamples(100));
    $("#clt-draw-1000")?.addEventListener("click", () => drawCltSamples(1000));
    $("#clt-reset-btn")?.addEventListener("click", () => {
      cltMeans = [];
      renderClt();
    });
    cltPopSel?.addEventListener("change", () => {
      cltMeans = [];
      drawCltSamples(300);
    });
    cltNSlider?.addEventListener("input", () => {
      cltMeans = [];
      drawCltSamples(300);
    });
    registerRedraw(renderClt);

    // --- Lab 2: Interactive Scatter & OLS Regression ---
    const scatterCanvas = $("#scatter-canvas");
    const residualsChk = $("#scatter-residuals-chk");
    const scN = $("#sc-out-n");
    const scR = $("#sc-out-r");
    const scR2 = $("#sc-out-r2");
    const scSlope = $("#sc-out-slope");
    const scEq = $("#sc-out-eq");
    const scComment = $("#sc-out-comment");

    const SCATTER_PRESETS = {
      pos: [
        { x: 14, y: 22 }, { x: 22, y: 29 }, { x: 30, y: 36 }, { x: 38, y: 45 },
        { x: 46, y: 49 }, { x: 54, y: 58 }, { x: 63, y: 66 }, { x: 72, y: 71 },
        { x: 81, y: 80 }, { x: 89, y: 87 }
      ],
      neg: [
        { x: 12, y: 86 }, { x: 21, y: 78 }, { x: 31, y: 68 }, { x: 42, y: 62 },
        { x: 52, y: 51 }, { x: 61, y: 45 }, { x: 72, y: 34 }, { x: 82, y: 28 },
        { x: 90, y: 18 }
      ],
      outlier: [
        { x: 15, y: 24 }, { x: 20, y: 28 }, { x: 25, y: 22 }, { x: 28, y: 31 },
        { x: 32, y: 26 }, { x: 36, y: 30 }, { x: 22, y: 19 }, { x: 30, y: 25 },
        { x: 92, y: 90 }
      ],
      curve: [
        { x: 12, y: 82 }, { x: 22, y: 56 }, { x: 32, y: 35 }, { x: 42, y: 22 },
        { x: 50, y: 18 }, { x: 58, y: 22 }, { x: 68, y: 35 }, { x: 78, y: 56 },
        { x: 88, y: 82 }
      ]
    };

    let scatterPoints = SCATTER_PRESETS.pos.map((p) => ({ ...p }));
    let lastScatterBounds = null;

    function renderScatter() {
      if (!scatterCanvas || views.scatter.hidden) return;
      const out = CHARTS.drawScatterRegression(scatterCanvas, scatterPoints, residualsChk.checked);
      lastScatterBounds = out.bounds;
      const reg = out.reg;
      scN.textContent = String(scatterPoints.length);
      if (!reg) {
        scR.textContent = "—";
        scR2.textContent = "—";
        scSlope.textContent = "—";
        scEq.textContent = "点を2つ以上置くと回帰直線を計算";
        return;
      }
      scR.textContent = (reg.r >= 0 ? "+" : "") + reg.r.toFixed(3);
      scR2.textContent = reg.r2.toFixed(3);
      scSlope.textContent = reg.slope.toFixed(3);
      const sign = reg.intercept >= 0 ? "+" : "−";
      scEq.textContent = `ŷ = ${reg.slope.toFixed(2)}x ${sign} ${Math.abs(reg.intercept).toFixed(2)}`;
      const absR = Math.abs(reg.r);
      if (absR >= 0.7) {
        scComment.textContent = "強い直線相関。残差（黄色い破線）が小さく、直線で高精度に予測できる";
      } else if (absR >= 0.4) {
        scComment.textContent = "中程度の直線相関。他の要因によるばらつきも混在";
      } else {
        scComment.textContent = "直線相関は弱い（または無相関）。U字型などの非線形パターンが隠れていないか散布図の形を確認";
      }
    }

    if (scatterCanvas) {
      scatterCanvas.addEventListener("click", (e) => {
        if (!lastScatterBounds) return;
        const rect = scatterCanvas.getBoundingClientRect();
        const cx = e.clientX - rect.left;
        const cy = e.clientY - rect.top;
        const { pad, plotW, plotH, xMin, xMax, yMin, yMax } = lastScatterBounds;
        const x = xMin + ((cx - pad.left) / plotW) * (xMax - xMin);
        const y = yMax - ((cy - pad.top) / plotH) * (yMax - yMin);
        if (x >= xMin && x <= xMax && y >= yMin && y <= yMax) {
          scatterPoints.push({ x, y });
          renderScatter();
        }
      });
    }

    $$("[data-scatter-preset]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const key = btn.getAttribute("data-scatter-preset");
        scatterPoints = SCATTER_PRESETS[key].map((p) => ({ ...p }));
        renderScatter();
      });
    });
    residualsChk?.addEventListener("change", renderScatter);
    $("#scatter-clear-btn")?.addEventListener("click", () => {
      scatterPoints = [];
      renderScatter();
    });
    registerRedraw(renderScatter);

    // --- Lab 3: A/B Test Calculator ---
    const abNa = $("#ab-na");
    const abCa = $("#ab-ca");
    const abNb = $("#ab-nb");
    const abCb = $("#ab-cb");
    const abCanvas = $("#ab-canvas");
    const abOutCvr = $("#ab-out-cvr");
    const abOutLift = $("#ab-out-lift");
    const abOutP = $("#ab-out-p");
    const abOutVerdict = $("#ab-out-verdict");
    const abOutDetail = $("#ab-out-detail");

    function renderAbTest() {
      if (!abCanvas || views.abtest.hidden) return;
      const nA = parseInt(abNa.value, 10);
      const cA = parseInt(abCa.value, 10);
      const nB = parseInt(abNb.value, 10);
      const cB = parseInt(abCb.value, 10);
      const res = CHARTS.computeAbTest(nA, cA, nB, cB);
      if (!res) {
        abOutVerdict.textContent = "入力エラー";
        abOutDetail.textContent = "成果数は 0 以上で訪問者数以下の整数を入力";
        return;
      }
      abOutCvr.textContent = `${(res.pA * 100).toFixed(2)}% → ${(res.pB * 100).toFixed(2)}%`;
      abOutLift.textContent = `${res.lift >= 0 ? "+" : ""}${res.lift.toFixed(1)}%`;
      abOutP.textContent = res.pValue < 0.0001 ? "< 0.0001" : res.pValue.toFixed(4);
      abOutVerdict.textContent = res.significant ? "有意差あり (p < 0.05)" : "有意差なし";
      abOutVerdict.className = "stat-tile-value " + (res.significant ? "is-success" : "is-warm");
      abOutDetail.textContent = `z統計量 = ${res.z.toFixed(2)}、差（B − A）= ${(res.diff * 100).toFixed(2)}pt、差の95%信頼区間 = [${(res.ciLow * 100).toFixed(2)}pt, ${(res.ciHigh * 100).toFixed(2)}pt]。${
        res.significant
          ? "95%信頼区間が 0 を跨いでおらず、偶然では説明しにくい差"
          : "95%信頼区間が 0 を含み、このデータだけでは偶然の誤差を否定できない"
      }`;
      CHARTS.drawAbTestChart(abCanvas, res);
    }

    [abNa, abCa, abNb, abCb].forEach((el) => el?.addEventListener("input", renderAbTest));
    registerRedraw(renderAbTest);

    // --- Lab 4: Quick Descriptive Data Calculator ---
    const qInput = $("#quick-data-input");
    const qCanvas = $("#quick-stats-canvas");
    const qsN = $("#qs-n");
    const qsMean = $("#qs-mean");
    const qsMedian = $("#qs-median");
    const qsSd = $("#qs-sd");
    const qsIqr = $("#qs-iqr");
    const qsSkew = $("#qs-skew");
    const qsExtra = $("#qs-extra");

    function renderQuickStats() {
      if (!qInput || !qCanvas || views.calc.hidden) return;
      const nums = (qInput.value.match(/-?\d+(?:\.\d+)?/g) || [])
        .map(Number)
        .filter(Number.isFinite);
      const st = CHARTS.computeDescriptiveStats(nums);
      if (!st) {
        qsN.textContent = "0";
        qsMean.textContent = "—";
        qsMedian.textContent = "—";
        qsSd.textContent = "—";
        qsIqr.textContent = "—";
        qsSkew.textContent = "—";
        qsExtra.textContent = "数値を入力（例：10, 20, 35, 42）";
        return;
      }
      qsN.textContent = String(st.n);
      qsMean.textContent = st.mean.toFixed(2);
      qsMedian.textContent = st.median.toFixed(2);
      qsSd.textContent = st.sampleSd.toFixed(2);
      qsIqr.textContent = st.iqr.toFixed(2);
      qsSkew.textContent = (st.skewness >= 0 ? "+" : "") + st.skewness.toFixed(2);
      const modeStr = st.modes.length ? st.modes.slice(0, 3).join(", ") : "なし（重複なし）";
      qsExtra.textContent = `最小値 ${st.min} ／ Q1 ${st.q1.toFixed(1)} ／ Q3 ${st.q3.toFixed(1)} ／ 最大値 ${st.max} ／ 不偏分散 ${st.sampleVar.toFixed(2)} ／ 最頻値 ${modeStr}`;
      CHARTS.drawQuickStatsChart(qCanvas, st, nums);
    }

    if (qInput) {
      qInput.value = DATA.SAMPLE_DATASETS.income.values;
      qInput.addEventListener("input", renderQuickStats);
    }
    $$("[data-sample-key]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const key = btn.getAttribute("data-sample-key");
        if (DATA.SAMPLE_DATASETS[key] && qInput) {
          qInput.value = DATA.SAMPLE_DATASETS[key].values;
          renderQuickStats();
        }
      });
    });
    registerRedraw(renderQuickStats);

    // Tab switching
    function openLab(key) {
      tabBtns.forEach((b) => {
        const active = b.getAttribute("data-lab") === key;
        b.classList.toggle("active", active);
        b.setAttribute("aria-selected", String(active));
      });
      Object.entries(views).forEach(([k, el]) => {
        if (el) el.hidden = k !== key;
      });
      if (key === "clt") renderClt();
      if (key === "scatter") renderScatter();
      if (key === "abtest") renderAbTest();
      if (key === "calc") renderQuickStats();
    }

    tabBtns.forEach((b) => {
      b.addEventListener("click", () => openLab(b.getAttribute("data-lab")));
    });

    // Seed initial CLT run so chart looks alive immediately
    drawCltSamples(400);
    openLab("clt");
  }

  /* ------------------------------------------------------------------------
     8. Chapter 7: Method Selector Wizard & Pitfalls Cards
     ------------------------------------------------------------------------ */
  function initGuideSection() {
    const qEl = $("#wizard-question");
    const optsEl = $("#wizard-options");
    const resEl = $("#wizard-result");
    const resetBtn = $("#wizard-reset-btn");

    function renderWizardStep(stepKey) {
      if (DATA.METHOD_WIZARD.results[stepKey]) {
        const r = DATA.METHOD_WIZARD.results[stepKey];
        qEl.textContent = "おすすめの統計手法：";
        optsEl.innerHTML = "";
        resEl.hidden = false;
        resEl.innerHTML = `
          <h4>${escapeHtml(r.method)}</h4>
          <p style="margin-bottom: 10px;">${escapeHtml(r.summary)}</p>
          <p style="font-size: 0.86rem; color: var(--text-secondary);"><strong>実務の注意点：</strong>${escapeHtml(r.caution)}</p>
        `;
        return;
      }
      const step = DATA.METHOD_WIZARD[stepKey];
      resEl.hidden = true;
      qEl.textContent = step.question;
      optsEl.innerHTML = step.options
        .map(
          (o) => `
          <button type="button" class="wizard-opt-btn" data-next="${escapeHtml(o.id)}">
            <strong>${escapeHtml(o.title)}</strong>
            <span>${escapeHtml(o.desc)}</span>
          </button>`
        )
        .join("");

      $$(".wizard-opt-btn", optsEl).forEach((btn) => {
        btn.addEventListener("click", () => renderWizardStep(btn.getAttribute("data-next")));
      });
    }

    if (qEl && optsEl) {
      resetBtn?.addEventListener("click", () => renderWizardStep("start"));
      renderWizardStep("start");
    }

    // Pitfalls Grid
    const pGrid = $("#pitfalls-grid");
    if (pGrid) {
      pGrid.innerHTML = DATA.PITFALLS.map(
        (pf) => `
          <article class="pitfall-card">
            <span class="pitfall-num">${escapeHtml(pf.num)}</span>
            <h3>${escapeHtml(pf.title)}</h3>
            <p style="font-size: 0.88rem; color: var(--text-secondary);">${escapeHtml(pf.desc)}</p>
            <div class="pitfall-example">${escapeHtml(pf.example)}</div>
            <div class="pitfall-tip">${escapeHtml(pf.tip)}</div>
          </article>`
      ).join("");
    }
  }

  /* ------------------------------------------------------------------------
     9. Chapter 8: 16-Question Quiz & 32-Term Glossary
     ------------------------------------------------------------------------ */
  function initQuizAndGlossary() {
    const stage = $("#quiz-stage");
    const catTabs = $$("#quiz-cat-tabs .tab-btn");
    let pool = [...DATA.QUIZ_QUESTIONS];
    let qIdx = 0;
    let score = 0;
    let answered = false;

    function renderQuiz() {
      if (!stage) return;
      if (qIdx >= pool.length) {
        const pct = Math.round((score / pool.length) * 100);
        const rank =
          pct >= 90
            ? "統計マスター"
            : pct >= 70
            ? "データ分析実務レベル"
            : pct >= 50
            ? "統計基礎クリア"
            : "復習のチャンス！";
        stage.innerHTML = `
          <div style="text-align: center; padding: 16px 0;">
            <span class="tag tag-teal">${escapeHtml(rank)}</span>
            <h3 style="font-size: 1.55rem; margin: 12px 0 8px;">スコア：${score} / ${pool.length} 問正解（${pct}%）</h3>
            <p style="color: var(--text-secondary); margin-bottom: 18px;">
              間違えたテーマの章や動く実験室をやり直すと定着する。
            </p>
            <button type="button" class="btn btn-primary" id="quiz-retry-btn">もう一度挑戦する</button>
          </div>`;
        $("#quiz-retry-btn", stage)?.addEventListener("click", () => {
          qIdx = 0;
          score = 0;
          answered = false;
          renderQuiz();
        });
        return;
      }

      const item = pool[qIdx];
      const letters = ["A", "B", "C", "D"];
      stage.innerHTML = `
        <div class="quiz-meta">
          <span class="tag tag-teal">${escapeHtml(item.catLabel)}</span>
          <span class="mono">問題 ${qIdx + 1} / ${pool.length} ・ 現在の正解 ${score}</span>
        </div>
        <div class="quiz-question">${escapeHtml(item.q)}</div>
        <div class="quiz-choices">
          ${item.choices
            .map(
              (c, i) => `
            <button type="button" class="quiz-choice" data-choice="${i}">
              <span class="choice-letter">${letters[i]}</span>
              <span>${escapeHtml(c)}</span>
            </button>`
            )
            .join("")}
        </div>
        <div class="quiz-feedback" id="quiz-feedback" hidden></div>
        <div style="display:flex;justify-content:flex-end;">
          <button type="button" class="btn btn-primary btn-sm" id="quiz-next-btn" hidden>
            ${qIdx + 1 < pool.length ? "次の問題へ →" : "結果を見る →"}
          </button>
        </div>`;

      const choiceBtns = $$(".quiz-choice", stage);
      const feedback = $("#quiz-feedback", stage);
      const nextBtn = $("#quiz-next-btn", stage);

      choiceBtns.forEach((btn) => {
        btn.addEventListener("click", () => {
          if (answered) return;
          answered = true;
          const picked = parseInt(btn.getAttribute("data-choice"), 10);
          const correct = picked === item.answer;
          if (correct) score++;

          choiceBtns.forEach((b, idx) => {
            b.disabled = true;
            if (idx === item.answer) b.classList.add("is-correct");
            else if (idx === picked && !correct) b.classList.add("is-wrong");
          });

          feedback.hidden = false;
          feedback.innerHTML = `
            <strong style="color: ${correct ? "var(--accent-success)" : "var(--accent-danger)"}">
              ${correct ? "正解！" : "惜しい！正解は " + letters[item.answer] + " です。"}
            </strong>
            <span>${escapeHtml(item.explanation)}</span>`;
          nextBtn.hidden = false;
        });
      });

      nextBtn.addEventListener("click", () => {
        qIdx++;
        answered = false;
        renderQuiz();
      });
    }

    catTabs.forEach((btn) => {
      btn.addEventListener("click", () => {
        const cat = btn.getAttribute("data-qcat");
        catTabs.forEach((b) => b.classList.toggle("active", b === btn));
        pool = cat === "all" ? [...DATA.QUIZ_QUESTIONS] : DATA.QUIZ_QUESTIONS.filter((q) => q.cat === cat);
        qIdx = 0;
        score = 0;
        answered = false;
        renderQuiz();
      });
    });
    renderQuiz();

    // Glossary
    const gGrid = $("#glossary-grid");
    const gInput = $("#glossary-filter-input");
    const gCount = $("#glossary-count-label");

    function renderGlossary(query = "") {
      if (!gGrid) return;
      const q = query.trim().toLowerCase();
      const filtered = DATA.GLOSSARY.filter((item) => {
        if (!q) return true;
        return (
          item.term.toLowerCase().includes(q) ||
          item.en.toLowerCase().includes(q) ||
          item.desc.toLowerCase().includes(q) ||
          item.cat.toLowerCase().includes(q)
        );
      });
      if (gCount) gCount.textContent = `${filtered.length} / ${DATA.GLOSSARY.length}語を表示中`;
      gGrid.innerHTML = filtered.length
        ? filtered
            .map(
              (g) => `
          <article class="glossary-item">
            <div class="glossary-head">
              <span class="glossary-term">${escapeHtml(g.term)}</span>
              <span class="tag">${escapeHtml(g.cat)}</span>
            </div>
            <span class="glossary-en">${escapeHtml(g.en)}</span>
            <p class="glossary-desc">${escapeHtml(g.desc)}</p>
            <div class="glossary-formula">${escapeHtml(g.formula)}</div>
          </article>`
            )
            .join("")
        : `<p style="color: var(--text-muted); grid-column: 1 / -1;">該当する用語が見つかりませんでした。</p>`;
    }

    gInput?.addEventListener("input", () => renderGlossary(gInput.value));
    renderGlossary("");
  }

  /* ------------------------------------------------------------------------
     9b. Explainer Videos: Inline Chapter Shelves, Full Library & Theater Modal
     ------------------------------------------------------------------------ */
  let openVideoTheaterFn = null;

  function initVideoLibrary() {
    const videos = DATA.VIDEOS || [];
    if (!videos.length) return;

    function pauseOtherVideos(exceptEl) {
      $$("video").forEach((v) => {
        if (v !== exceptEl && !v.paused) {
          try {
            v.pause();
          } catch (_) {}
        }
      });
    }

    function videoCardHtml(v, idx) {
      return `
        <article class="video-card" data-vidx="${idx}">
          <div class="video-stage">
            <video class="video-el" playsinline preload="none" poster="${escapeHtml(v.poster)}" aria-label="${escapeHtml(v.title)}">
              <source src="${escapeHtml(v.src)}" type="video/mp4" />
            </video>
            <button type="button" class="video-play-cover" aria-label="動画を再生：${escapeHtml(v.title)}">
              <span class="video-badge-num mono">VIDEO ${escapeHtml(v.num)}</span>
              <span class="video-play-circle" aria-hidden="true">
                <svg width="22" height="22" viewBox="0 0 24 24" fill="currentColor">
                  <polygon points="8,5 20,12 8,19"></polygon>
                </svg>
              </span>
              <span class="video-badge-dur mono">${escapeHtml(v.duration)}</span>
            </button>
          </div>
          <div class="video-card-body">
            <h4 class="video-card-title">${escapeHtml(v.title)}</h4>
            <p class="video-card-desc">${escapeHtml(v.desc)}</p>
            <div class="video-card-foot">
              <span class="video-card-chapter">${escapeHtml(v.chapter)} · ${escapeHtml(v.duration)}</span>
              <button type="button" class="video-expand-btn" data-open-theater="${idx}">
                <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                  <polyline points="15 3 21 3 21 9"></polyline>
                  <polyline points="9 21 3 21 3 15"></polyline>
                  <line x1="21" y1="3" x2="14" y2="10"></line>
                  <line x1="3" y1="21" x2="10" y2="14"></line>
                </svg>
                シアター
              </button>
            </div>
          </div>
          <div class="video-ended-bar">
            <a class="video-ended-pr" href="https://hisator-notebook.com/" target="_blank" rel="sponsored noopener noreferrer">
              <img src="./assets/hisator-logo.png" width="18" height="18" alt="" decoding="async" />
              <span>HisatorNotebook ↗</span>
              <span class="sponsor-pr-badge" style="font-size:0.62rem;padding:1px 5px;">PR</span>
            </a>
            <div style="display:flex;gap:6px;">
              <button type="button" class="video-expand-btn" data-replay-video>もう一度</button>
              <button type="button" class="video-expand-btn" data-open-theater="${(idx + 1) % videos.length}">次の動画 →</button>
            </div>
          </div>
        </article>`;
    }

    function bindVideoCards(root) {
      if (!root) return;
      $$(".video-card", root).forEach((card) => {
        const videoEl = $(".video-el", card);
        const coverBtn = $(".video-play-cover", card);
        const replayBtn = $("[data-replay-video]", card);

        if (coverBtn && videoEl) {
          coverBtn.addEventListener("click", () => {
            videoEl.controls = true;
            card.classList.add("is-playing");
            card.classList.remove("is-ended");
            pauseOtherVideos(videoEl);
            const p = videoEl.play();
            if (p && typeof p.catch === "function") p.catch(() => {});
          });
        }

        if (videoEl) {
          videoEl.addEventListener("play", () => {
            videoEl.controls = true;
            card.classList.add("is-playing");
            card.classList.remove("is-ended");
            pauseOtherVideos(videoEl);
          });
          videoEl.addEventListener("ended", () => {
            card.classList.add("is-ended");
          });
        }

        if (replayBtn && videoEl) {
          replayBtn.addEventListener("click", () => {
            card.classList.remove("is-ended");
            videoEl.currentTime = 0;
            pauseOtherVideos(videoEl);
            const p = videoEl.play();
            if (p && typeof p.catch === "function") p.catch(() => {});
          });
        }
      });

      $$("[data-open-theater]", root).forEach((btn) => {
        btn.addEventListener("click", () => {
          const idx = parseInt(btn.getAttribute("data-open-theater"), 10);
          if (Number.isFinite(idx) && openVideoTheaterFn) {
            openVideoTheaterFn(idx, true);
          }
        });
      });
    }

    // 1. Hero Featured Intro Video (Video 01)
    const heroSlot = $("#hero-featured-video-slot");
    if (heroSlot) {
      heroSlot.innerHTML = videoCardHtml(videos[0], 0);
      bindVideoCards(heroSlot);
    }

    // 2. Inline Chapter Video Shelves inside every chapter
    $$(".chapter-videos-slot").forEach((slot) => {
      const sec = slot.getAttribute("data-video-section");
      const heading = slot.getAttribute("data-video-heading") || "この章の解説動画";
      const matched = videos
        .map((v, idx) => ({ v, idx }))
        .filter((item) => item.v.section === sec);
      if (!matched.length) return;

      const count = matched.length;
      const colClass =
        count === 1 ? "cols-1" : count === 2 ? "cols-2" : count === 4 ? "cols-4" : "";

      slot.innerHTML = `
        <div class="chapter-videos-block">
          <div class="chapter-videos-head">
            <div class="chapter-videos-title-wrap">
              <span class="chapter-videos-badge">▶ 解説動画 · ${count}本</span>
              <h3 class="chapter-videos-heading">${escapeHtml(heading)}</h3>
            </div>
            <button type="button" class="btn btn-secondary btn-sm" data-open-theater="${matched[0].idx}">
              シアターで連続再生 ↗
            </button>
          </div>
          <div class="video-grid ${colClass}">
            ${matched.map(({ v, idx }) => videoCardHtml(v, idx)).join("")}
          </div>
        </div>`;
      bindVideoCards(slot);
    });

    // 3. Full 30-Video Filterable Hub (#video-library)
    const hubGrid = $("#video-hub-grid");
    const hubFilters = $$("#video-hub-filters .video-filter-btn");
    function renderHub(filterKey) {
      if (!hubGrid) return;
      const list = videos
        .map((v, idx) => ({ v, idx }))
        .filter(({ v }) => {
          if (filterKey === "all") return true;
          if (filterKey === "intro-review") {
            return v.section === "hero" || v.section === "quiz-glossary";
          }
          return v.section === filterKey;
        });
      hubGrid.innerHTML = list.map(({ v, idx }) => videoCardHtml(v, idx)).join("");
      bindVideoCards(hubGrid);
    }

    hubFilters.forEach((btn) => {
      btn.addEventListener("click", () => {
        hubFilters.forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        renderHub(btn.getAttribute("data-vfilter") || "all");
      });
    });
    renderHub("all");

    // 4. Theater Lightbox Modal (30-video Playlist + Auto-Next)
    const backdrop = $("#video-theater-backdrop");
    const videoEl = $("#theater-video");
    const badgeEl = $("#theater-badge");
    const titleEl = $("#theater-title");
    const descEl = $("#theater-desc");
    const progressEl = $("#theater-progress-label");
    const playlistEl = $("#theater-playlist");
    const prevBtn = $("#theater-prev-btn");
    const nextBtn = $("#theater-next-btn");
    const closeBtn = $("#theater-close-btn");
    const autoNextChk = $("#theater-autonext-chk");

    let curIndex = 0;
    let autoNextTimer = 0;

    if (playlistEl) {
      playlistEl.innerHTML = videos
        .map(
          (v, idx) => `
          <button type="button" class="theater-item" data-tidx="${idx}">
            <img class="theater-thumb" src="${escapeHtml(v.poster)}" alt="" loading="lazy" decoding="async" />
            <div>
              <span class="theater-item-meta">VIDEO ${escapeHtml(v.num)} · ${escapeHtml(v.chapter)} (${escapeHtml(v.duration)})</span>
              <span class="theater-item-title">${escapeHtml(v.title)}</span>
            </div>
          </button>`
        )
        .join("");
      $$(".theater-item", playlistEl).forEach((item) => {
        item.addEventListener("click", () => {
          const idx = parseInt(item.getAttribute("data-tidx"), 10);
          loadTheaterVideo(idx, true);
        });
      });
    }

    function loadTheaterVideo(idx, autoplay) {
      if (!videoEl || !videos.length) return;
      window.clearTimeout(autoNextTimer);
      curIndex = ((idx % videos.length) + videos.length) % videos.length;
      const v = videos[curIndex];

      if (badgeEl) badgeEl.textContent = `VIDEO ${v.num} / ${videos.length} · ${v.chapter}`;
      if (titleEl) titleEl.textContent = v.title;
      if (descEl) descEl.textContent = v.desc;
      if (progressEl) progressEl.textContent = `${curIndex + 1} / ${videos.length}`;

      pauseOtherVideos(videoEl);
      videoEl.poster = v.poster;
      videoEl.src = v.src;
      videoEl.load();
      if (autoplay) {
        const p = videoEl.play();
        if (p && typeof p.catch === "function") p.catch(() => {});
      }

      if (playlistEl) {
        $$(".theater-item", playlistEl).forEach((el, i) => {
          const isAct = i === curIndex;
          el.classList.toggle("active", isAct);
          if (isAct) {
            try {
              el.scrollIntoView({ block: "nearest", behavior: "smooth" });
            } catch (_) {}
          }
        });
      }
    }

    function openTheater(idx, autoplay = true) {
      if (!backdrop) return;
      backdrop.hidden = false;
      document.body.style.overflow = "hidden";
      loadTheaterVideo(idx, autoplay);
    }

    function closeTheater() {
      if (!backdrop) return;
      window.clearTimeout(autoNextTimer);
      backdrop.hidden = true;
      document.body.style.overflow = "";
      if (videoEl) {
        try {
          videoEl.pause();
        } catch (_) {}
      }
    }

    openVideoTheaterFn = openTheater;

    prevBtn?.addEventListener("click", () => loadTheaterVideo(curIndex - 1, true));
    nextBtn?.addEventListener("click", () => loadTheaterVideo(curIndex + 1, true));
    closeBtn?.addEventListener("click", closeTheater);
    backdrop?.addEventListener("click", (e) => {
      if (e.target === backdrop) closeTheater();
    });

    videoEl?.addEventListener("ended", () => {
      if (autoNextChk?.checked && !backdrop?.hidden) {
        autoNextTimer = window.setTimeout(() => {
          if (!backdrop.hidden && curIndex + 1 < videos.length) {
            loadTheaterVideo(curIndex + 1, true);
          }
        }, 1200);
      }
    });

    $("#hero-open-theater-btn")?.addEventListener("click", () => openTheater(0, true));
    $("#hero-play-all-btn")?.addEventListener("click", () => openTheater(0, true));

    document.addEventListener("keydown", (e) => {
      if (!backdrop || backdrop.hidden) return;
      if (e.key === "Escape") {
        e.preventDefault();
        closeTheater();
      } else if (e.key === "ArrowRight") {
        e.preventDefault();
        loadTheaterVideo(curIndex + 1, true);
      } else if (e.key === "ArrowLeft") {
        e.preventDefault();
        loadTheaterVideo(curIndex - 1, true);
      }
    });
  }

  /* ------------------------------------------------------------------------
     10. Global Search Command Modal (/ or Cmd+K)
     ------------------------------------------------------------------------ */
  function initGlobalSearch() {
    const backdrop = $("#search-modal-backdrop");
    const openBtn = $("#open-search-btn");
    const closeBtn = $("#close-search-btn");
    const input = $("#global-search-input");
    const resultsEl = $("#global-search-results");
    if (!backdrop || !input || !resultsEl) return;

    const index = [
      ...DATA.SEARCH_SECTIONS.map((s) => ({
        title: s.title,
        meta: "章へジャンプ",
        searchText: (s.title + " " + s.tags).toLowerCase(),
        action: () => {
          window.location.hash = s.anchor;
        }
      })),
      ...(DATA.VIDEOS || []).map((v, idx) => ({
        title: `▶ 動画 ${v.num}：${v.title}`,
        meta: `解説動画 · ${v.chapter} (${v.duration}) — ${v.desc.slice(0, 38)}…`,
        searchText: `${v.title} ${v.chapter} ${v.desc} ${v.tags}`.toLowerCase(),
        action: () => {
          if (openVideoTheaterFn) openVideoTheaterFn(idx, true);
        }
      })),
      ...DATA.GLOSSARY.map((g) => ({
        title: `${g.term}（${g.en}）`,
        meta: `用語辞書 · ${g.cat} — ${g.desc.slice(0, 42)}…`,
        searchText: `${g.term} ${g.en} ${g.cat} ${g.desc}`.toLowerCase(),
        action: () => {
          const gInput = $("#glossary-filter-input");
          if (gInput) {
            gInput.value = g.term;
            gInput.dispatchEvent(new Event("input"));
          }
          window.location.hash = "#glossary";
        }
      }))
    ];

    function renderResults(q) {
      const kw = q.trim().toLowerCase();
      const hits = index
        .filter((item) => !kw || item.searchText.includes(kw))
        .slice(0, 14);
      resultsEl.innerHTML = hits.length
        ? hits
            .map(
              (h, idx) => `
            <button type="button" class="search-result-item" data-sidx="${idx}">
              <span class="search-result-title">${escapeHtml(h.title)}</span>
              <span class="search-result-meta">${escapeHtml(h.meta)}</span>
            </button>`
            )
            .join("")
        : `<p style="padding:14px;color:var(--text-muted);font-size:0.88rem;">該当する項目がありません。</p>`;

      $$(".search-result-item", resultsEl).forEach((btn) => {
        btn.addEventListener("click", () => {
          const h = hits[parseInt(btn.getAttribute("data-sidx"), 10)];
          closeModal();
          if (h) h.action();
        });
      });
    }

    function openModal() {
      backdrop.hidden = false;
      input.value = "";
      renderResults("");
      window.setTimeout(() => input.focus(), 20);
    }

    function closeModal() {
      backdrop.hidden = true;
    }

    openBtn?.addEventListener("click", openModal);
    closeBtn?.addEventListener("click", closeModal);
    backdrop.addEventListener("click", (e) => {
      if (e.target === backdrop) closeModal();
    });
    input.addEventListener("input", () => renderResults(input.value));

    document.addEventListener("keydown", (e) => {
      const theaterOpen = !($("#video-theater-backdrop")?.hidden ?? true);
      if (theaterOpen) return;
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        openModal();
      } else if (
        e.key === "/" &&
        backdrop.hidden &&
        !/^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement?.tagName || "")
      ) {
        e.preventDefault();
        openModal();
      } else if (e.key === "Escape" && !backdrop.hidden) {
        closeModal();
      }
    });
  }

  /* ------------------------------------------------------------------------
     11. Visitor Counter (Abacus Global API + Personal Visit Counter)
     ------------------------------------------------------------------------ */
  function initVisitorCounter() {
    const headerCountEl = $("#header-visitor-count");
    const footerCountEl = $("#footer-visitor-count");
    const personalEl = $("#personal-visit-count");
    const statusDot = $("#vc-status-dot");
    const statusNote = $("#vc-status-note");

    // 1) Personal browser visit count (increment once per browser session)
    let personalVisits = 1;
    try {
      const prev = parseInt(window.localStorage.getItem(PERSONAL_VISIT_STORAGE) || "0", 10);
      const validPrev = Number.isFinite(prev) && prev >= 0 ? prev : 0;
      const alreadyInSession = window.sessionStorage.getItem(SESSION_VISIT_FLAG) === "1";
      personalVisits = alreadyInSession ? Math.max(1, validPrev) : validPrev + 1;
      if (!alreadyInSession) {
        window.localStorage.setItem(PERSONAL_VISIT_STORAGE, String(personalVisits));
        window.sessionStorage.setItem(SESSION_VISIT_FLAG, "1");
      }
    } catch (_) {
      personalVisits = 1;
    }
    if (personalEl) personalEl.textContent = personalVisits.toLocaleString("ja-JP");

    function renderGlobalCount(num, isLive, noteText) {
      const formatted = Math.max(1, Math.floor(num)).toLocaleString("ja-JP");
      if (headerCountEl) headerCountEl.textContent = formatted;
      if (footerCountEl) footerCountEl.textContent = formatted;
      if (statusDot) statusDot.classList.toggle("is-fallback", !isLive);
      if (statusNote) statusNote.textContent = noteText;
    }

    // 2) Global visitor counter via Abacus API (once per browser per day)
    const now = new Date();
    const today = `${now.getFullYear()}-${now.getMonth() + 1}-${now.getDate()}`;
    let lastDay = null;
    let cachedCount = null;
    try {
      lastDay = window.localStorage.getItem(VISITOR_DAY_STORAGE);
      const rawCache = parseInt(window.localStorage.getItem(VISITOR_LAST_COUNT_STORAGE) || "", 10);
      if (Number.isFinite(rawCache) && rawCache > 0) cachedCount = rawCache;
    } catch (_) {
      lastDay = null;
    }

    const isLocalHost =
      !/^https?:$/.test(window.location.protocol) ||
      window.location.hostname === "localhost" ||
      window.location.hostname === "127.0.0.1";
    const alreadyCountedToday = lastDay === today;

    function applyFallback() {
      const fallbackVal = cachedCount ? Math.max(cachedCount, personalVisits) : personalVisits;
      renderGlobalCount(
        fallbackVal,
        false,
        isLocalHost ? "ローカル環境（公開後に全体集計）" : "オフライン記録（ローカル表示）"
      );
    }

    if (typeof window.fetch !== "function" || !/^https?:$/.test(window.location.protocol)) {
      applyFallback();
      return;
    }

    function callAbacus(mode) {
      const url = `${VISITOR_API_BASE}/${mode}/${VISITOR_NAMESPACE}/${VISITOR_KEY}`;
      const controller = typeof AbortController === "function" ? new AbortController() : null;
      const timer = controller ? window.setTimeout(() => controller.abort(), 7000) : 0;

      return window
        .fetch(url, {
          cache: "no-store",
          credentials: "omit",
          signal: controller ? controller.signal : undefined
        })
        .then((res) => {
          if (res.status === 404 && mode === "get" && !isLocalHost) {
            return callAbacus("hit");
          }
          if (!res.ok) return null;
          return res.json();
        })
        .then((data) => {
          if (!data) {
            applyFallback();
            return;
          }
          const raw = data.value !== undefined ? data.value : data.count;
          const n = Number(raw);
          if (!Number.isFinite(n) || n < 0) {
            applyFallback();
            return;
          }
          const displayNum = Math.max(1, Math.floor(n));
          renderGlobalCount(
            displayNum,
            true,
            isLocalHost ? "全体集計（ローカル閲覧は非加算）" : "全訪問者リアルタイム集計"
          );
          try {
            window.localStorage.setItem(VISITOR_LAST_COUNT_STORAGE, String(displayNum));
            if (mode === "hit" && !alreadyCountedToday) {
              window.localStorage.setItem(VISITOR_DAY_STORAGE, today);
            }
          } catch (_) {}
        })
        .catch(() => {
          applyFallback();
        })
        .finally(() => {
          if (timer) window.clearTimeout(timer);
        });
    }

    const initialMode = isLocalHost || alreadyCountedToday ? "get" : "hit";
    callAbacus(initialMode);
  }

  /* ------------------------------------------------------------------------
     Boot
     ------------------------------------------------------------------------ */
  document.addEventListener("DOMContentLoaded", () => {
    initTheme();
    initNavigation();
    initHeroNormal();
    initDescriptiveDemos();
    initProbabilitySection();
    initInferenceSection();
    initLabSection();
    initGuideSection();
    initQuizAndGlossary();
    initVideoLibrary();
    initGlobalSearch();
    initVisitorCounter();
  });
})();
