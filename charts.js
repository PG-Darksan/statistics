/* ==========================================================================
   統計学アトラス (Statistics Atlas) — Math Engine & Canvas Visualization
   High-DPI responsive Canvas renderers & exact statistical functions
   ========================================================================== */

window.STATS_ATLAS_CHARTS = (function () {
  "use strict";

  /* ------------------------------------------------------------------------
     Theme-aware Color Palette Helper
     ------------------------------------------------------------------------ */
  function getPalette() {
    const dark = document.documentElement.getAttribute("data-theme") === "dark";
    return {
      bg: dark ? "#18212d" : "#fbf9f4",
      axis: dark ? "#4a596c" : "#b8b2a6",
      grid: dark ? "rgba(148, 163, 184, 0.14)" : "rgba(18, 32, 53, 0.08)",
      text: dark ? "#e5e1d8" : "#1a2a40",
      muted: dark ? "#93a3b8" : "#647285",
      teal: dark ? "#40c4c4" : "#1f6e73",
      tealFill: dark ? "rgba(64, 196, 196, 0.24)" : "rgba(31, 110, 115, 0.20)",
      tealFillStrong: dark ? "rgba(64, 196, 196, 0.42)" : "rgba(31, 110, 115, 0.36)",
      tealFillLight: dark ? "rgba(64, 196, 196, 0.10)" : "rgba(31, 110, 115, 0.09)",
      warm: dark ? "#e87054" : "#c94a30",
      warmFill: dark ? "rgba(232, 112, 84, 0.26)" : "rgba(201, 74, 48, 0.22)",
      amber: dark ? "#e7a944" : "#c58320",
      amberFill: dark ? "rgba(231, 169, 68, 0.24)" : "rgba(197, 131, 32, 0.20)",
      success: dark ? "#3ebd84" : "#29845b",
      pointStroke: dark ? "#121922" : "#ffffff"
    };
  }

  function setupCanvas(canvas, cssHeight) {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const rect = canvas.parentElement
      ? canvas.parentElement.getBoundingClientRect()
      : { width: 600 };
    const w = Math.max(260, Math.floor(rect.width));
    const h = cssHeight;
    canvas.style.width = w + "px";
    canvas.style.height = h + "px";
    canvas.width = Math.round(w * dpr);
    canvas.height = Math.round(h * dpr);
    const ctx = canvas.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    return { ctx, w, h, p: getPalette() };
  }

  /* ------------------------------------------------------------------------
     Core Mathematical & Statistical Functions
     ------------------------------------------------------------------------ */
  function logGamma(z) {
    const g = 7;
    const c = [
      0.99999999999980993,
      676.5203681218851,
      -1259.1392167224028,
      771.32342877765313,
      -176.61502916214059,
      12.507343278686905,
      -0.13857109526572012,
      9.9843695780195716e-6,
      1.5056327351493116e-7
    ];
    if (z < 0.5) {
      return Math.log(Math.PI / Math.sin(Math.PI * z)) - logGamma(1 - z);
    }
    z -= 1;
    let x = c[0];
    for (let i = 1; i < g + 2; i++) {
      x += c[i] / (z + i);
    }
    const t = z + g + 0.5;
    return 0.5 * Math.log(2 * Math.PI) + (z + 0.5) * Math.log(t) - t + Math.log(x);
  }

  function logFactorial(n) {
    return logGamma(n + 1);
  }

  function erf(x) {
    const sign = x < 0 ? -1 : 1;
    const ax = Math.abs(x);
    const t = 1 / (1 + 0.3275911 * ax);
    const y =
      1 -
      (((((1.061405429 * t - 1.453152027) * t + 1.421413741) * t - 0.284496736) * t +
        0.254829592) *
        t) *
        Math.exp(-ax * ax);
    return sign * y;
  }

  function normalPdf(x, mu, sigma) {
    const z = (x - mu) / sigma;
    return Math.exp(-0.5 * z * z) / (sigma * Math.sqrt(2 * Math.PI));
  }

  function normalCdf(x, mu, sigma) {
    return 0.5 * (1 + erf((x - mu) / (sigma * Math.SQRT2)));
  }

  function binomialPmf(k, n, p) {
    if (k < 0 || k > n) return 0;
    if (p <= 0) return k === 0 ? 1 : 0;
    if (p >= 1) return k === n ? 1 : 0;
    const logC = logFactorial(n) - logFactorial(k) - logFactorial(n - k);
    return Math.exp(logC + k * Math.log(p) + (n - k) * Math.log(1 - p));
  }

  function poissonPmf(k, lambda) {
    if (k < 0) return 0;
    return Math.exp(k * Math.log(lambda) - lambda - logFactorial(k));
  }

  function tPdf(x, df) {
    const logCoef =
      logGamma((df + 1) / 2) - 0.5 * Math.log(df * Math.PI) - logGamma(df / 2);
    return Math.exp(logCoef - ((df + 1) / 2) * Math.log(1 + (x * x) / df));
  }

  function chiSqPdf(x, df) {
    if (x <= 0) return df === 2 ? 0.5 : 0;
    const k2 = df / 2;
    const logVal = (k2 - 1) * Math.log(x) - x / 2 - k2 * Math.log(2) - logGamma(k2);
    return Math.exp(logVal);
  }

  function expPdf(x, lambda) {
    return x < 0 ? 0 : lambda * Math.exp(-lambda * x);
  }

  function randNormal() {
    let u = 0;
    let v = 0;
    while (u === 0) u = Math.random();
    while (v === 0) v = Math.random();
    return Math.sqrt(-2.0 * Math.log(u)) * Math.cos(2.0 * Math.PI * v);
  }

  function quantile(sorted, q) {
    const pos = (sorted.length - 1) * q;
    const base = Math.floor(pos);
    const rest = pos - base;
    if (sorted[base + 1] !== undefined) {
      return sorted[base] + rest * (sorted[base + 1] - sorted[base]);
    }
    return sorted[base];
  }

  function computeDescriptiveStats(values) {
    const n = values.length;
    if (n === 0) return null;
    const sorted = [...values].sort((a, b) => a - b);
    const sum = values.reduce((a, b) => a + b, 0);
    const mean = sum / n;
    const median = quantile(sorted, 0.5);
    const q1 = quantile(sorted, 0.25);
    const q3 = quantile(sorted, 0.75);
    const iqr = q3 - q1;

    // Mode (rounded to 2 decimals)
    const freq = new Map();
    let maxFreq = 0;
    for (const v of values) {
      const key = Number(v.toFixed(2));
      const c = (freq.get(key) || 0) + 1;
      freq.set(key, c);
      if (c > maxFreq) maxFreq = c;
    }
    const modes = maxFreq > 1 ? [...freq.entries()].filter(([, c]) => c === maxFreq).map(([k]) => k) : [];

    let ss = 0;
    let m3 = 0;
    for (const v of values) {
      const d = v - mean;
      ss += d * d;
      m3 += d * d * d;
    }
    const popVar = ss / n;
    const sampleVar = n > 1 ? ss / (n - 1) : 0;
    const popSd = Math.sqrt(popVar);
    const sampleSd = Math.sqrt(sampleVar);
    const skewness = popSd > 0 ? m3 / n / Math.pow(popSd, 3) : 0;

    return {
      n,
      sum,
      min: sorted[0],
      max: sorted[n - 1],
      range: sorted[n - 1] - sorted[0],
      mean,
      median,
      q1,
      q3,
      iqr,
      modes,
      popVar,
      sampleVar,
      popSd,
      sampleSd,
      skewness,
      sorted
    };
  }

  function computeLinearRegression(points) {
    const n = points.length;
    if (n < 2) return null;
    let sumX = 0;
    let sumY = 0;
    for (const pt of points) {
      sumX += pt.x;
      sumY += pt.y;
    }
    const meanX = sumX / n;
    const meanY = sumY / n;
    let sxx = 0;
    let syy = 0;
    let sxy = 0;
    for (const pt of points) {
      const dx = pt.x - meanX;
      const dy = pt.y - meanY;
      sxx += dx * dx;
      syy += dy * dy;
      sxy += dx * dy;
    }
    if (sxx === 0) return null;
    const slope = sxy / sxx;
    const intercept = meanY - slope * meanX;
    const r = syy > 0 ? sxy / Math.sqrt(sxx * syy) : 0;
    const r2 = r * r;
    return { n, meanX, meanY, slope, intercept, r, r2 };
  }

  function computeAbTest(nA, convA, nB, convB) {
    if (nA <= 0 || nB <= 0 || convA < 0 || convB < 0 || convA > nA || convB > nB) {
      return null;
    }
    const pA = convA / nA;
    const pB = convB / nB;
    const diff = pB - pA;
    const lift = pA > 0 ? (diff / pA) * 100 : 0;
    const pPool = (convA + convB) / (nA + nB);
    const sePool = Math.sqrt(pPool * (1 - pPool) * (1 / nA + 1 / nB));
    const z = sePool > 0 ? diff / sePool : 0;
    const pValue = Math.max(0, Math.min(1, 2 * (1 - normalCdf(Math.abs(z), 0, 1))));
    const seDiff = Math.sqrt((pA * (1 - pA)) / nA + (pB * (1 - pB)) / nB);
    const ciLow = diff - 1.96 * seDiff;
    const ciHigh = diff + 1.96 * seDiff;
    const seA = Math.sqrt((pA * (1 - pA)) / nA);
    const seB = Math.sqrt((pB * (1 - pB)) / nB);
    return { pA, pB, diff, lift, z, pValue, ciLow, ciHigh, seA, seB, significant: pValue < 0.05 };
  }

  /* ------------------------------------------------------------------------
     1. Hero Interactive Normal Distribution (68-95-99.7% Rule)
     ------------------------------------------------------------------------ */
  function drawHeroNormal(canvas, mu, sigma) {
    const { ctx, w, h, p } = setupCanvas(canvas, 235);
    const pad = { top: 24, right: 18, bottom: 36, left: 18 };
    const plotW = w - pad.left - pad.right;
    const plotH = h - pad.top - pad.bottom;

    ctx.fillStyle = p.bg;
    ctx.fillRect(0, 0, w, h);

    const xMin = -5;
    const xMax = 5;
    const yMax = 0.86;
    const toX = (x) => pad.left + ((x - xMin) / (xMax - xMin)) * plotW;
    const toY = (y) => pad.top + plotH - (y / yMax) * plotH;

    // Horizontal guide lines
    ctx.strokeStyle = p.grid;
    ctx.lineWidth = 1;
    for (let i = 1; i <= 3; i++) {
      const gy = pad.top + (plotH * i) / 4;
      ctx.beginPath();
      ctx.moveTo(pad.left, gy);
      ctx.lineTo(w - pad.right, gy);
      ctx.stroke();
    }

    function fillBand(a, b, color) {
      const start = Math.max(xMin, a);
      const end = Math.min(xMax, b);
      if (end <= start) return;
      ctx.beginPath();
      ctx.moveTo(toX(start), toY(0));
      const steps = 80;
      for (let i = 0; i <= steps; i++) {
        const x = start + ((end - start) * i) / steps;
        const y = Math.min(yMax, normalPdf(x, mu, sigma));
        ctx.lineTo(toX(x), toY(y));
      }
      ctx.lineTo(toX(end), toY(0));
      ctx.closePath();
      ctx.fillStyle = color;
      ctx.fill();
    }

    // 3σ, 2σ, 1σ layered fills
    fillBand(mu - 3 * sigma, mu + 3 * sigma, p.tealFillLight);
    fillBand(mu - 2 * sigma, mu + 2 * sigma, p.tealFill);
    fillBand(mu - sigma, mu + sigma, p.tealFillStrong);

    // Main PDF curve
    ctx.beginPath();
    const curveSteps = 220;
    for (let i = 0; i <= curveSteps; i++) {
      const x = xMin + ((xMax - xMin) * i) / curveSteps;
      const y = Math.min(yMax, normalPdf(x, mu, sigma));
      if (i === 0) ctx.moveTo(toX(x), toY(y));
      else ctx.lineTo(toX(x), toY(y));
    }
    ctx.strokeStyle = p.teal;
    ctx.lineWidth = 2.6;
    ctx.stroke();

    // Mean vertical line
    const peakY = Math.min(yMax, normalPdf(mu, mu, sigma));
    ctx.save();
    ctx.setLineDash([4, 4]);
    ctx.strokeStyle = p.warm;
    ctx.lineWidth = 1.8;
    ctx.beginPath();
    ctx.moveTo(toX(mu), toY(0));
    ctx.lineTo(toX(mu), toY(peakY));
    ctx.stroke();
    ctx.restore();

    // Peak dot + label
    ctx.fillStyle = p.warm;
    ctx.beginPath();
    ctx.arc(toX(mu), toY(peakY), 4, 0, Math.PI * 2);
    ctx.fill();

    ctx.font = '600 11px "JetBrains Mono", monospace';
    ctx.textAlign = "center";
    ctx.fillStyle = p.warm;
    ctx.fillText(`μ=${mu.toFixed(1)}`, toX(mu), Math.max(14, toY(peakY) - 8));

    // X Axis & ticks
    ctx.strokeStyle = p.axis;
    ctx.lineWidth = 1.2;
    ctx.beginPath();
    ctx.moveTo(pad.left, toY(0));
    ctx.lineTo(w - pad.right, toY(0));
    ctx.stroke();

    ctx.fillStyle = p.muted;
    ctx.font = '11px "JetBrains Mono", monospace';
    for (let tick = -4; tick <= 4; tick += 2) {
      const tx = toX(tick);
      ctx.beginPath();
      ctx.moveTo(tx, toY(0));
      ctx.lineTo(tx, toY(0) + 5);
      ctx.stroke();
      ctx.fillText(String(tick), tx, toY(0) + 19);
    }
  }

  /* ------------------------------------------------------------------------
     2. Mean vs Median Outlier Demo (Income Dot Plot)
     ------------------------------------------------------------------------ */
  function drawOutlierDemo(canvas, baseIncomes, extraIncome) {
    const { ctx, w, h, p } = setupCanvas(canvas, 210);
    const data = [...baseIncomes, extraIncome];
    const stats = computeDescriptiveStats(data);
    const pad = { top: 44, right: 24, bottom: 38, left: 24 };
    const plotW = w - pad.left - pad.right;
    const baseY = h - pad.bottom;

    ctx.fillStyle = p.bg;
    ctx.fillRect(0, 0, w, h);

    const xMin = 200;
    const xMax = Math.max(1200, extraIncome + 120);
    const toX = (v) => pad.left + ((v - xMin) / (xMax - xMin)) * plotW;

    // Axis
    ctx.strokeStyle = p.axis;
    ctx.lineWidth = 1.2;
    ctx.beginPath();
    ctx.moveTo(pad.left, baseY);
    ctx.lineTo(w - pad.right, baseY);
    ctx.stroke();

    // Ticks
    const tickCount = 5;
    ctx.fillStyle = p.muted;
    ctx.font = '11px "JetBrains Mono", monospace';
    ctx.textAlign = "center";
    for (let i = 0; i <= tickCount; i++) {
      const v = Math.round(xMin + ((xMax - xMin) * i) / tickCount);
      const tx = toX(v);
      ctx.beginPath();
      ctx.moveTo(tx, baseY);
      ctx.lineTo(tx, baseY + 5);
      ctx.stroke();
      ctx.fillText(v + "万", tx, baseY + 20);
    }

    // Draw individual people dots (stagger close dots vertically)
    const sorted = [...data].sort((a, b) => a - b);
    const placed = [];
    for (const v of sorted) {
      const px = toX(v);
      let row = 0;
      for (const prev of placed) {
        if (Math.abs(prev.x - px) < 13 && prev.row === row) {
          row++;
        }
      }
      placed.push({ x: px, row, val: v });
      const py = baseY - 16 - row * 16;
      const isExtra = v === extraIncome && extraIncome >= 800;
      ctx.beginPath();
      ctx.arc(px, py, isExtra ? 6.5 : 5.5, 0, Math.PI * 2);
      ctx.fillStyle = isExtra ? p.warm : p.teal;
      ctx.fill();
      ctx.strokeStyle = p.pointStroke;
      ctx.lineWidth = 1.5;
      ctx.stroke();
    }

    // Median Line
    const medX = toX(stats.median);
    ctx.strokeStyle = p.teal;
    ctx.lineWidth = 2.2;
    ctx.beginPath();
    ctx.moveTo(medX, pad.top - 8);
    ctx.lineTo(medX, baseY);
    ctx.stroke();

    // Mean Line
    const meanX = toX(stats.mean);
    ctx.strokeStyle = p.warm;
    ctx.lineWidth = 2.2;
    ctx.setLineDash([5, 3]);
    ctx.beginPath();
    ctx.moveTo(meanX, pad.top - 8);
    ctx.lineTo(meanX, baseY);
    ctx.stroke();
    ctx.setLineDash([]);

    // Labels avoiding overlap and horizontal clipping
    ctx.font = '700 11.5px "Noto Sans JP", sans-serif';
    ctx.textAlign = "left";
    const medText = `中央値 ${Math.round(stats.median)}万円`;
    const meanText = `平均値 ${Math.round(stats.mean)}万円`;
    const medW = ctx.measureText(medText).width;
    const meanW = ctx.measureText(meanText).width;
    const minX = 10;
    const maxRight = w - 10;

    let medLabelX = Math.max(minX, Math.min(maxRight - medW, medX - medW / 2));
    let meanLabelX = Math.max(minX, Math.min(maxRight - meanW, meanX - meanW / 2));
    const overlap = !(medLabelX + medW + 10 < meanLabelX || meanLabelX + meanW + 10 < medLabelX);

    ctx.fillStyle = p.teal;
    ctx.fillText(medText, medLabelX, 16);

    ctx.fillStyle = p.warm;
    ctx.fillText(meanText, meanLabelX, overlap ? 32 : 16);

    return stats;
  }

  /* ------------------------------------------------------------------------
     3. Six Major Distributions Gallery Renderer
     ------------------------------------------------------------------------ */
  function drawDistributionChart(canvas, distKey, params) {
    const { ctx, w, h, p } = setupCanvas(canvas, 280);
    const pad = { top: 24, right: 24, bottom: 40, left: 46 };
    const plotW = w - pad.left - pad.right;
    const plotH = h - pad.top - pad.bottom;

    ctx.fillStyle = p.bg;
    ctx.fillRect(0, 0, w, h);

    const isDiscrete = distKey === "binomial" || distKey === "poisson";
    let xMin = -5;
    let xMax = 5;
    let yMax = 0.5;
    let points = [];
    let meanVal = 0;

    if (distKey === "normal") {
      const { mu, sigma } = params;
      xMin = -6;
      xMax = 6;
      meanVal = mu;
      yMax = Math.max(0.45, normalPdf(mu, mu, sigma) * 1.15);
      for (let i = 0; i <= 240; i++) {
        const x = xMin + ((xMax - xMin) * i) / 240;
        points.push({ x, y: normalPdf(x, mu, sigma) });
      }
    } else if (distKey === "binomial") {
      const { n, p: prob } = params;
      xMin = -0.5;
      xMax = n + 0.5;
      meanVal = n * prob;
      let maxP = 0;
      for (let k = 0; k <= n; k++) {
        const val = binomialPmf(k, n, prob);
        if (val > maxP) maxP = val;
        points.push({ x: k, y: val });
      }
      yMax = Math.max(0.12, maxP * 1.18);
    } else if (distKey === "poisson") {
      const { lambda } = params;
      const maxK = Math.max(12, Math.ceil(lambda + 4 * Math.sqrt(lambda) + 3));
      xMin = -0.5;
      xMax = maxK + 0.5;
      meanVal = lambda;
      let maxP = 0;
      for (let k = 0; k <= maxK; k++) {
        const val = poissonPmf(k, lambda);
        if (val > maxP) maxP = val;
        points.push({ x: k, y: val });
      }
      yMax = Math.max(0.12, maxP * 1.18);
    } else if (distKey === "t") {
      const { df } = params;
      xMin = -5.5;
      xMax = 5.5;
      meanVal = 0;
      yMax = 0.46;
      for (let i = 0; i <= 240; i++) {
        const x = xMin + ((xMax - xMin) * i) / 240;
        points.push({ x, y: tPdf(x, df) });
      }
    } else if (distKey === "chisq") {
      const { df } = params;
      xMin = 0;
      xMax = Math.max(14, df + 4 * Math.sqrt(2 * df));
      meanVal = df;
      let maxP = 0;
      for (let i = 1; i <= 240; i++) {
        const x = xMin + ((xMax - xMin) * i) / 240;
        const y = Math.min(0.6, chiSqPdf(x, df));
        if (y > maxP) maxP = y;
        points.push({ x, y });
      }
      yMax = Math.max(0.18, maxP * 1.18);
    } else if (distKey === "exponential") {
      const { lambda } = params;
      xMin = 0;
      xMax = 8;
      meanVal = 1 / lambda;
      yMax = Math.max(0.8, lambda * 1.15);
      for (let i = 0; i <= 240; i++) {
        const x = xMin + ((xMax - xMin) * i) / 240;
        points.push({ x, y: expPdf(x, lambda) });
      }
    }

    const toX = (x) => pad.left + ((x - xMin) / (xMax - xMin)) * plotW;
    const toY = (y) => pad.top + plotH - (y / yMax) * plotH;

    // Grid & Y labels
    ctx.strokeStyle = p.grid;
    ctx.fillStyle = p.muted;
    ctx.font = '10.5px "JetBrains Mono", monospace';
    ctx.textAlign = "right";
    for (let i = 0; i <= 4; i++) {
      const val = (yMax * i) / 4;
      const gy = toY(val);
      ctx.beginPath();
      ctx.moveTo(pad.left, gy);
      ctx.lineTo(w - pad.right, gy);
      ctx.stroke();
      ctx.fillText(val.toFixed(2), pad.left - 8, gy + 3.5);
    }

    if (isDiscrete) {
      const barW = Math.max(4, Math.min(26, (plotW / points.length) * 0.72));
      for (const pt of points) {
        const bx = toX(pt.x) - barW / 2;
        const by = toY(pt.y);
        const bh = toY(0) - by;
        ctx.fillStyle = p.tealFillStrong;
        ctx.strokeStyle = p.teal;
        ctx.lineWidth = 1.4;
        ctx.fillRect(bx, by, barW, bh);
        ctx.strokeRect(bx, by, barW, bh);
      }
    } else {
      // Fill area
      ctx.beginPath();
      ctx.moveTo(toX(points[0].x), toY(0));
      for (const pt of points) ctx.lineTo(toX(pt.x), toY(pt.y));
      ctx.lineTo(toX(points[points.length - 1].x), toY(0));
      ctx.closePath();
      ctx.fillStyle = p.tealFill;
      ctx.fill();

      // Main curve
      ctx.beginPath();
      points.forEach((pt, idx) => {
        if (idx === 0) ctx.moveTo(toX(pt.x), toY(pt.y));
        else ctx.lineTo(toX(pt.x), toY(pt.y));
      });
      ctx.strokeStyle = p.teal;
      ctx.lineWidth = 2.6;
      ctx.stroke();

      // Standard normal overlay for t-distribution comparison
      if (distKey === "t") {
        ctx.save();
        ctx.setLineDash([5, 4]);
        ctx.beginPath();
        for (let i = 0; i <= 200; i++) {
          const x = xMin + ((xMax - xMin) * i) / 200;
          const y = normalPdf(x, 0, 1);
          if (i === 0) ctx.moveTo(toX(x), toY(y));
          else ctx.lineTo(toX(x), toY(y));
        }
        ctx.strokeStyle = p.warm;
        ctx.lineWidth = 1.8;
        ctx.stroke();
        ctx.restore();

        ctx.font = '600 11px "Noto Sans JP", sans-serif';
        ctx.textAlign = "right";
        ctx.fillStyle = p.warm;
        ctx.fillText("破線：標準正規分布 N(0, 1)", w - pad.right - 4, pad.top + 14);
      }
    }

    // Mean vertical line
    if (meanVal >= xMin && meanVal <= xMax) {
      ctx.save();
      ctx.setLineDash([4, 3]);
      ctx.strokeStyle = p.amber;
      ctx.lineWidth = 1.6;
      ctx.beginPath();
      ctx.moveTo(toX(meanVal), pad.top);
      ctx.lineTo(toX(meanVal), toY(0));
      ctx.stroke();
      ctx.restore();

      ctx.fillStyle = p.amber;
      ctx.font = '700 11px "JetBrains Mono", monospace';
      ctx.textAlign = "left";
      ctx.fillText(`E[X]=${meanVal.toFixed(2)}`, Math.min(w - pad.right - 80, toX(meanVal) + 6), pad.top + 14);
    }

    // X Axis & labels
    ctx.strokeStyle = p.axis;
    ctx.lineWidth = 1.2;
    ctx.beginPath();
    ctx.moveTo(pad.left, toY(0));
    ctx.lineTo(w - pad.right, toY(0));
    ctx.stroke();

    ctx.fillStyle = p.muted;
    ctx.font = '10.5px "JetBrains Mono", monospace';
    ctx.textAlign = "center";
    const xTicks = 6;
    for (let i = 0; i <= xTicks; i++) {
      const xv = xMin + ((xMax - xMin) * i) / xTicks;
      const tx = toX(xv);
      ctx.beginPath();
      ctx.moveTo(tx, toY(0));
      ctx.lineTo(tx, toY(0) + 5);
      ctx.stroke();
      const label = isDiscrete ? String(Math.round(xv)) : xv.toFixed(1);
      ctx.fillText(label, tx, toY(0) + 19);
    }
  }

  /* ------------------------------------------------------------------------
     4. 95% Confidence Interval 20-Trial Simulation
     ------------------------------------------------------------------------ */
  function drawConfidenceIntervals(canvas, intervals, trueMean) {
    const { ctx, w, h, p } = setupCanvas(canvas, 320);
    const pad = { top: 28, right: 20, bottom: 32, left: 38 };
    const plotW = w - pad.left - pad.right;
    const plotH = h - pad.top - pad.bottom;

    ctx.fillStyle = p.bg;
    ctx.fillRect(0, 0, w, h);

    const xMin = trueMean - 18;
    const xMax = trueMean + 18;
    const toX = (v) => pad.left + ((v - xMin) / (xMax - xMin)) * plotW;

    // True mean line
    const tx = toX(trueMean);
    ctx.save();
    ctx.setLineDash([5, 4]);
    ctx.strokeStyle = p.amber;
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(tx, pad.top - 8);
    ctx.lineTo(tx, h - pad.bottom);
    ctx.stroke();
    ctx.restore();

    ctx.fillStyle = p.amber;
    ctx.font = '700 11px "Noto Sans JP", sans-serif';
    ctx.textAlign = "center";
    ctx.fillText(`真の母平均 μ = ${trueMean}`, tx, 14);

    // Draw each interval row
    const rowH = plotH / intervals.length;
    intervals.forEach((iv, idx) => {
      const cy = pad.top + rowH * (idx + 0.5);
      const color = iv.hits ? p.teal : p.warm;
      const x1 = Math.max(pad.left, toX(iv.low));
      const x2 = Math.min(w - pad.right, toX(iv.high));
      const xm = toX(iv.mean);

      ctx.strokeStyle = color;
      ctx.lineWidth = iv.hits ? 2 : 2.6;
      ctx.beginPath();
      ctx.moveTo(x1, cy);
      ctx.lineTo(x2, cy);
      ctx.stroke();

      // End caps
      ctx.beginPath();
      ctx.moveTo(x1, cy - 3.5);
      ctx.lineTo(x1, cy + 3.5);
      ctx.moveTo(x2, cy - 3.5);
      ctx.lineTo(x2, cy + 3.5);
      ctx.stroke();

      // Sample mean dot
      ctx.fillStyle = color;
      ctx.beginPath();
      ctx.arc(xm, cy, 3.2, 0, Math.PI * 2);
      ctx.fill();

      // Index number
      ctx.fillStyle = p.muted;
      ctx.font = '10px "JetBrains Mono", monospace';
      ctx.textAlign = "right";
      ctx.fillText(String(idx + 1), pad.left - 8, cy + 3.5);
    });

    // Bottom axis
    ctx.strokeStyle = p.axis;
    ctx.lineWidth = 1.2;
    ctx.beginPath();
    ctx.moveTo(pad.left, h - pad.bottom);
    ctx.lineTo(w - pad.right, h - pad.bottom);
    ctx.stroke();

    ctx.fillStyle = p.muted;
    ctx.font = '10.5px "JetBrains Mono", monospace';
    ctx.textAlign = "center";
    for (let v = trueMean - 15; v <= trueMean + 15; v += 5) {
      ctx.fillText(String(v), toX(v), h - pad.bottom + 18);
    }
  }

  /* ------------------------------------------------------------------------
     5. Lab 1: Central Limit Theorem (CLT) Histogram + Theoretical Overlay
     ------------------------------------------------------------------------ */
  function sampleFromPopulation(popType) {
    if (popType === "uniform") return Math.random() * 10;
    if (popType === "skewed") {
      // Truncated exponential-like right-skewed on [0, 10]
      const u = Math.max(1e-6, Math.random());
      return Math.min(10, -2.2 * Math.log(u));
    }
    if (popType === "bimodal") {
      const center = Math.random() < 0.5 ? 2.2 : 7.8;
      return Math.max(0, Math.min(10, center + randNormal() * 0.9));
    }
    // dice 1..6 scaled to 1..6
    return Math.floor(Math.random() * 6) + 1;
  }

  function getPopulationMeta(popType) {
    if (popType === "uniform") return { min: 0, max: 10, mu: 5, sd: 10 / Math.sqrt(12), label: "一様分布 [0, 10]" };
    if (popType === "skewed") return { min: 0, max: 10, mu: 2.18, sd: 2.08, label: "右に歪んだ分布（指数型）" };
    if (popType === "bimodal") return { min: 0, max: 10, mu: 5.0, sd: 2.94, label: "二峰性分布（2つの山）" };
    return { min: 1, max: 6, mu: 3.5, sd: Math.sqrt(35 / 12), label: "サイコロ（1〜6均等）" };
  }

  function drawCltHistogram(canvas, means, popType, sampleN) {
    const { ctx, w, h, p } = setupCanvas(canvas, 280);
    const meta = getPopulationMeta(popType);
    const pad = { top: 28, right: 20, bottom: 38, left: 42 };
    const plotW = w - pad.left - pad.right;
    const plotH = h - pad.top - pad.bottom;

    ctx.fillStyle = p.bg;
    ctx.fillRect(0, 0, w, h);

    const bins = 30;
    const xMin = meta.min;
    const xMax = meta.max;
    const binW = (xMax - xMin) / bins;
    const counts = new Array(bins).fill(0);

    for (const m of means) {
      const idx = Math.min(bins - 1, Math.max(0, Math.floor((m - xMin) / binW)));
      counts[idx]++;
    }

    const total = means.length;
    const densities = counts.map((c) => (total > 0 ? c / (total * binW) : 0));
    const se = meta.sd / Math.sqrt(sampleN);
    const theoPeak = normalPdf(meta.mu, meta.mu, se);
    const maxDensity = Math.max(0.2, theoPeak * 1.18, ...densities.map((d) => d * 1.15));

    const toX = (x) => pad.left + ((x - xMin) / (xMax - xMin)) * plotW;
    const toY = (d) => pad.top + plotH - (d / maxDensity) * plotH;

    // Grid
    ctx.strokeStyle = p.grid;
    ctx.lineWidth = 1;
    for (let i = 1; i <= 3; i++) {
      const gy = pad.top + (plotH * i) / 4;
      ctx.beginPath();
      ctx.moveTo(pad.left, gy);
      ctx.lineTo(w - pad.right, gy);
      ctx.stroke();
    }

    // Bars
    const barPxW = plotW / bins;
    for (let i = 0; i < bins; i++) {
      const bx = pad.left + i * barPxW;
      const by = toY(densities[i]);
      const bh = toY(0) - by;
      if (bh > 0.5) {
        ctx.fillStyle = p.tealFillStrong;
        ctx.strokeStyle = p.teal;
        ctx.lineWidth = 1;
        ctx.fillRect(bx + 1, by, Math.max(1, barPxW - 2), bh);
        ctx.strokeRect(bx + 1, by, Math.max(1, barPxW - 2), bh);
      }
    }

    // Theoretical Normal curve overlay when n >= 2
    if (sampleN >= 2) {
      ctx.beginPath();
      for (let i = 0; i <= 200; i++) {
        const x = xMin + ((xMax - xMin) * i) / 200;
        const y = Math.min(maxDensity, normalPdf(x, meta.mu, se));
        if (i === 0) ctx.moveTo(toX(x), toY(y));
        else ctx.lineTo(toX(x), toY(y));
      }
      ctx.strokeStyle = p.warm;
      ctx.lineWidth = 2.2;
      ctx.stroke();

      ctx.font = '600 11px "Noto Sans JP", sans-serif';
      ctx.fillStyle = p.warm;
      ctx.textAlign = "right";
      ctx.fillText(`理論正規曲線 N(${meta.mu.toFixed(1)}, SE=${se.toFixed(2)})`, w - pad.right - 4, pad.top + 12);
    }

    if (total === 0) {
      ctx.fillStyle = p.muted;
      ctx.font = '600 13px "Noto Sans JP", sans-serif';
      ctx.textAlign = "center";
      ctx.fillText("上の「抽出」ボタンを押してシミュレーションを開始してください", w / 2, h / 2);
    }

    // X Axis
    ctx.strokeStyle = p.axis;
    ctx.lineWidth = 1.2;
    ctx.beginPath();
    ctx.moveTo(pad.left, toY(0));
    ctx.lineTo(w - pad.right, toY(0));
    ctx.stroke();

    ctx.fillStyle = p.muted;
    ctx.font = '10.5px "JetBrains Mono", monospace';
    ctx.textAlign = "center";
    const steps = 5;
    for (let i = 0; i <= steps; i++) {
      const xv = xMin + ((xMax - xMin) * i) / steps;
      ctx.fillText(xv.toFixed(1), toX(xv), toY(0) + 18);
    }
  }

  /* ------------------------------------------------------------------------
     6. Lab 2: Interactive Scatter & OLS Regression Canvas
     ------------------------------------------------------------------------ */
  function drawScatterRegression(canvas, points, showResiduals) {
    const { ctx, w, h, p } = setupCanvas(canvas, 310);
    const pad = { top: 20, right: 24, bottom: 38, left: 44 };
    const plotW = w - pad.left - pad.right;
    const plotH = h - pad.top - pad.bottom;

    ctx.fillStyle = p.bg;
    ctx.fillRect(0, 0, w, h);

    const xMin = 0;
    const xMax = 100;
    const yMin = 0;
    const yMax = 100;
    const toX = (x) => pad.left + ((x - xMin) / (xMax - xMin)) * plotW;
    const toY = (y) => pad.top + plotH - ((y - yMin) / (yMax - yMin)) * plotH;

    // Grid
    ctx.strokeStyle = p.grid;
    ctx.lineWidth = 1;
    ctx.fillStyle = p.muted;
    ctx.font = '10.5px "JetBrains Mono", monospace';
    for (let v = 0; v <= 100; v += 20) {
      const gx = toX(v);
      const gy = toY(v);
      ctx.beginPath();
      ctx.moveTo(gx, pad.top);
      ctx.lineTo(gx, h - pad.bottom);
      ctx.stroke();
      ctx.beginPath();
      ctx.moveTo(pad.left, gy);
      ctx.lineTo(w - pad.right, gy);
      ctx.stroke();

      ctx.textAlign = "center";
      ctx.fillText(String(v), gx, h - pad.bottom + 18);
      ctx.textAlign = "right";
      ctx.fillText(String(v), pad.left - 8, gy + 3.5);
    }

    const reg = computeLinearRegression(points);

    // Residuals
    if (reg && showResiduals) {
      ctx.save();
      ctx.setLineDash([3, 3]);
      ctx.strokeStyle = p.amber;
      ctx.lineWidth = 1.4;
      for (const pt of points) {
        const yHat = reg.intercept + reg.slope * pt.x;
        ctx.beginPath();
        ctx.moveTo(toX(pt.x), toY(pt.y));
        ctx.lineTo(toX(pt.x), toY(Math.max(yMin, Math.min(yMax, yHat))));
        ctx.stroke();
      }
      ctx.restore();
    }

    // OLS Regression line
    if (reg) {
      const y0 = reg.intercept + reg.slope * xMin;
      const y1 = reg.intercept + reg.slope * xMax;
      ctx.save();
      ctx.beginPath();
      ctx.rect(pad.left, pad.top, plotW, plotH);
      ctx.clip();
      ctx.strokeStyle = p.warm;
      ctx.lineWidth = 2.6;
      ctx.beginPath();
      ctx.moveTo(toX(xMin), toY(y0));
      ctx.lineTo(toX(xMax), toY(y1));
      ctx.stroke();
      ctx.restore();

      // Centroid cross
      const cx = toX(reg.meanX);
      const cy = toY(reg.meanY);
      ctx.strokeStyle = p.amber;
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(cx - 6, cy);
      ctx.lineTo(cx + 6, cy);
      ctx.moveTo(cx, cy - 6);
      ctx.lineTo(cx, cy + 6);
      ctx.stroke();
    }

    // Points
    for (const pt of points) {
      ctx.beginPath();
      ctx.arc(toX(pt.x), toY(pt.y), 5.5, 0, Math.PI * 2);
      ctx.fillStyle = p.teal;
      ctx.fill();
      ctx.strokeStyle = p.pointStroke;
      ctx.lineWidth = 1.6;
      ctx.stroke();
    }

    return { reg, bounds: { pad, plotW, plotH, xMin, xMax, yMin, yMax } };
  }

  /* ------------------------------------------------------------------------
     7. Lab 3: A/B Test Distribution Comparison Chart
     ------------------------------------------------------------------------ */
  function drawAbTestChart(canvas, res) {
    const { ctx, w, h, p } = setupCanvas(canvas, 240);
    const pad = { top: 28, right: 24, bottom: 38, left: 24 };
    const plotW = w - pad.left - pad.right;
    const plotH = h - pad.top - pad.bottom;

    ctx.fillStyle = p.bg;
    ctx.fillRect(0, 0, w, h);

    if (!res || (res.seA === 0 && res.seB === 0)) return;
    const seA = Math.max(res.seA, 1e-4);
    const seB = Math.max(res.seB, 1e-4);
    const xMin = Math.max(0, Math.min(res.pA - 4 * seA, res.pB - 4 * seB));
    const xMax = Math.min(1, Math.max(res.pA + 4 * seA, res.pB + 4 * seB));
    if (xMax <= xMin) return;

    const peakA = normalPdf(res.pA, res.pA, seA);
    const peakB = normalPdf(res.pB, res.pB, seB);
    const yMax = Math.max(peakA, peakB) * 1.22;

    const toX = (x) => pad.left + ((x - xMin) / (xMax - xMin)) * plotW;
    const toY = (y) => pad.top + plotH - (y / yMax) * plotH;

    function drawCurve(mu, se, strokeColor, fillColor, label) {
      ctx.beginPath();
      ctx.moveTo(toX(xMin), toY(0));
      for (let i = 0; i <= 200; i++) {
        const x = xMin + ((xMax - xMin) * i) / 200;
        ctx.lineTo(toX(x), toY(normalPdf(x, mu, se)));
      }
      ctx.lineTo(toX(xMax), toY(0));
      ctx.closePath();
      ctx.fillStyle = fillColor;
      ctx.fill();

      ctx.beginPath();
      for (let i = 0; i <= 200; i++) {
        const x = xMin + ((xMax - xMin) * i) / 200;
        const y = normalPdf(x, mu, se);
        if (i === 0) ctx.moveTo(toX(x), toY(y));
        else ctx.lineTo(toX(x), toY(y));
      }
      ctx.strokeStyle = strokeColor;
      ctx.lineWidth = 2.4;
      ctx.stroke();

      ctx.fillStyle = strokeColor;
      ctx.font = '700 11px "Noto Sans JP", sans-serif';
      ctx.textAlign = "center";
      ctx.fillText(`${label} ${(mu * 100).toFixed(2)}%`, toX(mu), Math.max(14, toY(normalPdf(mu, mu, se)) - 7));
    }

    drawCurve(res.pA, seA, p.teal, p.tealFill, "A");
    drawCurve(res.pB, seB, p.warm, p.warmFill, "B");

    // X axis
    ctx.strokeStyle = p.axis;
    ctx.lineWidth = 1.2;
    ctx.beginPath();
    ctx.moveTo(pad.left, toY(0));
    ctx.lineTo(w - pad.right, toY(0));
    ctx.stroke();

    ctx.fillStyle = p.muted;
    ctx.font = '10.5px "JetBrains Mono", monospace';
    ctx.textAlign = "center";
    for (let i = 0; i <= 5; i++) {
      const xv = xMin + ((xMax - xMin) * i) / 5;
      ctx.fillText((xv * 100).toFixed(1) + "%", toX(xv), toY(0) + 18);
    }
  }

  /* ------------------------------------------------------------------------
     8. Lab 4: Quick Data Analyzer (Histogram + Box Plot)
     ------------------------------------------------------------------------ */
  function drawQuickStatsChart(canvas, stats, values) {
    const { ctx, w, h, p } = setupCanvas(canvas, 280);
    const pad = { top: 22, right: 24, bottom: 72, left: 40 };
    const histH = h - pad.top - pad.bottom;
    const plotW = w - pad.left - pad.right;

    ctx.fillStyle = p.bg;
    ctx.fillRect(0, 0, w, h);

    if (!stats || values.length === 0) return;

    const minV = stats.min;
    const maxV = stats.max === stats.min ? stats.min + 1 : stats.max;
    const margin = (maxV - minV) * 0.06;
    const xMin = minV - margin;
    const xMax = maxV + margin;
    const toX = (v) => pad.left + ((v - xMin) / (xMax - xMin)) * plotW;

    // Histogram
    const bins = Math.min(18, Math.max(5, Math.ceil(Math.sqrt(values.length) + 1)));
    const binW = (maxV - minV) / bins || 1;
    const counts = new Array(bins).fill(0);
    for (const v of values) {
      const idx = Math.min(bins - 1, Math.max(0, Math.floor((v - minV) / binW)));
      counts[idx]++;
    }
    const maxC = Math.max(1, ...counts);
    const baseY = pad.top + histH;

    for (let i = 0; i < bins; i++) {
      const x1 = toX(minV + i * binW);
      const x2 = toX(minV + (i + 1) * binW);
      const bh = (counts[i] / maxC) * (histH - 8);
      if (bh > 0) {
        ctx.fillStyle = p.tealFillStrong;
        ctx.strokeStyle = p.teal;
        ctx.lineWidth = 1.2;
        ctx.fillRect(x1 + 1, baseY - bh, Math.max(2, x2 - x1 - 2), bh);
        ctx.strokeRect(x1 + 1, baseY - bh, Math.max(2, x2 - x1 - 2), bh);
      }
    }

    // Mean line on histogram
    const meanX = toX(stats.mean);
    ctx.save();
    ctx.setLineDash([4, 3]);
    ctx.strokeStyle = p.warm;
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(meanX, pad.top);
    ctx.lineTo(meanX, baseY);
    ctx.stroke();
    ctx.restore();

    ctx.fillStyle = p.warm;
    ctx.font = '700 10.5px "Noto Sans JP", sans-serif';
    ctx.textAlign = "center";
    ctx.fillText(`平均 ${stats.mean.toFixed(1)}`, meanX, 13);

    // Axis
    ctx.strokeStyle = p.axis;
    ctx.lineWidth = 1.2;
    ctx.beginPath();
    ctx.moveTo(pad.left, baseY);
    ctx.lineTo(w - pad.right, baseY);
    ctx.stroke();

    // Box plot below axis
    const boxY = baseY + 26;
    const boxH = 18;
    const lowerFence = stats.q1 - 1.5 * stats.iqr;
    const upperFence = stats.q3 + 1.5 * stats.iqr;
    const nonOutliers = stats.sorted.filter((v) => v >= lowerFence && v <= upperFence);
    const whiskerLow = nonOutliers.length ? nonOutliers[0] : stats.min;
    const whiskerHigh = nonOutliers.length ? nonOutliers[nonOutliers.length - 1] : stats.max;
    const outliers = stats.sorted.filter((v) => v < lowerFence || v > upperFence);

    // Whiskers
    ctx.strokeStyle = p.text;
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    ctx.moveTo(toX(whiskerLow), boxY);
    ctx.lineTo(toX(stats.q1), boxY);
    ctx.moveTo(toX(stats.q3), boxY);
    ctx.lineTo(toX(whiskerHigh), boxY);
    ctx.moveTo(toX(whiskerLow), boxY - 6);
    ctx.lineTo(toX(whiskerLow), boxY + 6);
    ctx.moveTo(toX(whiskerHigh), boxY - 6);
    ctx.lineTo(toX(whiskerHigh), boxY + 6);
    ctx.stroke();

    // IQR Box
    const q1x = toX(stats.q1);
    const q3x = toX(stats.q3);
    ctx.fillStyle = p.tealFill;
    ctx.strokeStyle = p.teal;
    ctx.lineWidth = 1.8;
    ctx.fillRect(q1x, boxY - boxH / 2, Math.max(2, q3x - q1x), boxH);
    ctx.strokeRect(q1x, boxY - boxH / 2, Math.max(2, q3x - q1x), boxH);

    // Median bar
    ctx.strokeStyle = p.warm;
    ctx.lineWidth = 2.6;
    ctx.beginPath();
    ctx.moveTo(toX(stats.median), boxY - boxH / 2);
    ctx.lineTo(toX(stats.median), boxY + boxH / 2);
    ctx.stroke();

    // Outliers
    for (const ov of outliers) {
      ctx.beginPath();
      ctx.arc(toX(ov), boxY, 3.6, 0, Math.PI * 2);
      ctx.fillStyle = p.warm;
      ctx.fill();
    }

    // Box plot label + ticks
    ctx.fillStyle = p.muted;
    ctx.font = '10px "JetBrains Mono", monospace';
    ctx.textAlign = "left";
    ctx.fillText("箱ひげ図", 4, boxY + 3.5);

    ctx.textAlign = "center";
    for (let i = 0; i <= 4; i++) {
      const xv = xMin + ((xMax - xMin) * i) / 4;
      ctx.fillText(xv.toFixed(0), toX(xv), h - 10);
    }
  }

  return {
    normalPdf,
    normalCdf,
    randNormal,
    computeDescriptiveStats,
    computeLinearRegression,
    computeAbTest,
    sampleFromPopulation,
    getPopulationMeta,
    drawHeroNormal,
    drawOutlierDemo,
    drawDistributionChart,
    drawConfidenceIntervals,
    drawCltHistogram,
    drawScatterRegression,
    drawAbTestChart,
    drawQuickStatsChart
  };
})();
