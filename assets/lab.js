/* classification-lab: the live graphs.
   Plain JavaScript, no libraries. Models are trained in Python (tools/export_lab_data.py); this file only draws
   the saved results and does simple arithmetic, which tests/test_lab_js.py compares with scikit-learn. */
(function () {
  "use strict";

  // ------------------------------------------------------------------ arithmetic (tested)
  const CODE = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz";
  const DECODE = Object.fromEntries([...CODE].map((c, i) => [c, i / 61]));

  const math = {
    decode: (s) => Float32Array.from(s, (c) => DECODE[c]),
    sigmoid: (z) => 1 / (1 + Math.exp(-z)),
    /* Snow is called on the cold side of a line that leans with dryness. */
    lineSaysSnow: (t, h, cut, tilt) => t < cut + (tilt * (90 - h)) / 10,
    count(points, rule) {
      const c = { tp: 0, fp: 0, fn: 0, tn: 0 };
      for (const [t, h, snow] of points) c[rule(t, h) ? (snow ? "tp" : "fp") : snow ? "fn" : "tn"]++;
      return c;
    },
    accuracy: (c) => (c.tp + c.tn) / (c.tp + c.fp + c.fn + c.tn),
    logLoss(points, a, b) {
      let sum = 0;
      for (const [t, , snow] of points) {
        const p = Math.min(1 - 1e-12, Math.max(1e-12, math.sigmoid(a + b * t)));
        sum -= snow ? Math.log(p) : Math.log(1 - p);
      }
      return sum / points.length;
    },
    density: (x, m, v) => Math.exp((-(x - m) * (x - m)) / (2 * v)) / Math.sqrt(2 * Math.PI * v),
    bayes(nb, t, h) {
      const like = [0, 1].map((c) => [math.density(t, nb.mean[c][0], nb.var[c][0]), math.density(h, nb.mean[c][1], nb.var[c][1])]);
      const score = [0, 1].map((c) => nb.prior[c] * like[c][0] * like[c][1]);
      return { like, score, snow: score[1] / (score[0] + score[1]) };
    },
  };
  if (typeof module !== "undefined" && module.exports) { module.exports = math; return; }

  // ------------------------------------------------------------------ helpers
  const here = document.currentScript.src.replace(/lab\.js.*$/, "");
  const pct = (x, d = 1) => (100 * x).toFixed(d) + "%";
  const deg = (t) => (Math.abs(t) < 0.05 ? "0.0" : t.toFixed(1).replace("-", "−")) + " °C";
  const el = (tag, cls, html) => { const e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; };
  const css = (name) => getComputedStyle(document.body).getPropertyValue(name).trim();
  const rgb = (hex) => [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16));
  const redraw = new Set();
  let uid = 0;

  function frame(root, title) {
    root.innerHTML = "";
    const plot = el("div", "lab-plot"), side = el("div", "lab-side");
    root.setAttribute("role", "group");
    root.setAttribute("aria-label", title);
    root.append(plot, side);
    return { plot, side };
  }
  function slider(side, label, { min, max, step, value, show }, onInput) {
    const id = "lab-" + ++uid, box = el("div", "lab-slider");
    box.innerHTML = `<label for="${id}">${label}</label><output for="${id}"></output><input type="range" id="${id}" min="${min}" max="${max}" step="${step}" value="${value}">`;
    const input = box.querySelector("input"), out = box.querySelector("output");
    const sync = () => { out.textContent = show(+input.value); input.setAttribute("aria-valuetext", out.textContent); };
    input.addEventListener("input", () => { sync(); onInput(+input.value); });
    sync();
    side.append(box);
    return { set(v) { input.value = v; sync(); }, get: () => +input.value };
  }
  function choice(side, label, options, value, onPick) {
    const id = "lab-" + ++uid, box = el("fieldset", "lab-choice");
    box.innerHTML = `<legend>${label}</legend>` + options.map(([v, text]) => `<label><input type="radio" name="${id}" value="${v}"${v === value ? " checked" : ""}><span>${text}</span></label>`).join("");
    box.addEventListener("change", (e) => onPick(e.target.value));
    side.append(box);
  }
  function button(side, text, onClick) {
    const b = el("button", "lab-button", text);
    b.type = "button";
    b.addEventListener("click", onClick);
    side.append(b);
  }
  function tiles(side, names) {
    const box = el("div", "lab-tiles");
    const cells = names.map((n) => { const t = el("div", "lab-tile", `<span class="k">${n}</span><span class="v"></span>`); box.append(t); return t.querySelector(".v"); });
    side.append(box);
    return (values) => values.forEach((v, i) => { cells[i].textContent = v; });
  }
  function bubble(side) {
    const b = el("div", "lab-bubble", `<img src="${here}art/miguel-head.svg" alt="Miguel, cartoon" width="56" height="56"><p aria-live="polite"></p>`);
    side.append(b);
    const p = b.querySelector("p");
    return (t) => { if (p.innerHTML !== t) p.innerHTML = t; };
  }
  const KEY = `<span><svg viewBox="0 0 12 12"><circle cx="6" cy="6" r="4.5" fill="var(--rain)"/></svg>rain</span><span><svg viewBox="0 0 12 12"><path d="M6 .6 11.4 6 6 11.4.6 6Z" fill="var(--snow)"/></svg>snow</span>`;

  // ------------------------------------------------------------------ the map of temperature and humidity
  const M = { l: 46, r: 10, t: 10, b: 40 };
  function map(plot, lab, label) {
    const G = lab.grid, box = el("div", "lab-map"), canvas = el("canvas"), tip = el("div", "lab-tip");
    canvas.setAttribute("role", "img");
    canvas.setAttribute("aria-label", label);
    box.append(canvas, tip);
    plot.append(el("div", "lab-key", KEY + `<span class="soft"><i class="wash rain"></i>model says rain</span><span class="soft"><i class="wash snow"></i>model says snow</span>`), box);
    const state = { prob: null, points: [], lines: [] };
    let w = 0, h = 0;
    const X = (t) => M.l + ((t - G.t0) / (G.t1 - G.t0)) * (w - M.l - M.r);
    const Y = (v) => h - M.b - ((v - G.h0) / (G.h1 - G.h0)) * (h - M.t - M.b);
    const soft = el("canvas"); soft.width = G.nt; soft.height = G.nh;

    function draw() {
      w = box.clientWidth; h = Math.round(Math.min(430, Math.max(270, w * 0.66)));
      if (!w) return;
      const d = Math.min(2, window.devicePixelRatio || 1), c = canvas.getContext("2d");
      canvas.width = w * d; canvas.height = h * d; canvas.style.height = h + "px";
      c.setTransform(d, 0, 0, d, 0, 0);
      const rain = css("--rain"), snow = css("--snow"), ink = css("--lab-ink"), muted = css("--lab-muted"), ground = css("--lab-surface");
      c.fillStyle = ground; c.fillRect(0, 0, w, h);
      if (state.prob) {
        const s = soft.getContext("2d"), img = s.createImageData(G.nt, G.nh), R = rgb(rain), S = rgb(snow);
        for (let j = 0; j < G.nh; j++) for (let i = 0; i < G.nt; i++) {
          const p = state.prob[j * G.nt + i], k = 4 * ((G.nh - 1 - j) * G.nt + i), col = p > 0.5 ? S : R;
          img.data[k] = col[0]; img.data[k + 1] = col[1]; img.data[k + 2] = col[2];
          img.data[k + 3] = 26 + 78 * Math.min(1, Math.abs(p - 0.5) * 2);
        }
        s.putImageData(img, 0, 0);
        c.imageSmoothingEnabled = false;
        c.drawImage(soft, X(G.t0), Y(G.h1), X(G.t1) - X(G.t0), Y(G.h0) - Y(G.h1));
      }
      // axes
      c.font = "12px system-ui, sans-serif"; c.fillStyle = muted; c.strokeStyle = css("--lab-grid"); c.lineWidth = 1;
      c.textAlign = "center";
      for (let t = -3; t <= 6; t += w < 420 ? 3 : 1) { c.fillText(String(t).replace("-", "−"), X(t), h - M.b + 17); c.beginPath(); c.moveTo(X(t), Y(G.h1)); c.lineTo(X(t), Y(G.h0)); c.stroke(); }
      c.textAlign = "right";
      for (let v = 50; v <= 100; v += 10) c.fillText(v, M.l - 7, Y(v) + 4);
      c.textAlign = "center"; c.fillStyle = ink;
      c.fillText("Temperature (°C)", (M.l + w - M.r) / 2, h - 6);
      c.save(); c.translate(12, (h - M.b) / 2); c.rotate(-Math.PI / 2); c.fillText("Relative humidity (%)", 0, 0); c.restore();
      // observations: the recorded values are rounded, so nudge repeats apart a little
      const r = w < 420 ? 2.1 : 2.7;
      c.globalAlpha = 0.62;
      state.points.forEach(([t, v, sn], i) => {
        const x = X(t) + (((i * 7919) % 11) - 5) * 0.5, y = Y(v) + (((i * 104729) % 13) - 6) * 0.45;
        c.fillStyle = sn ? snow : rain; c.beginPath();
        if (sn) { const q = r * 1.35; c.moveTo(x, y - q); c.lineTo(x + q, y); c.lineTo(x, y + q); c.lineTo(x - q, y); c.closePath(); } else c.arc(x, y, r, 0, 6.3);
        c.fill();
      });
      c.globalAlpha = 1;
      if (state.prob) edge(c, ink);
      for (const l of state.lines) { c.strokeStyle = ink; c.lineWidth = 2.5; c.save(); c.beginPath(); c.rect(X(G.t0), Y(G.h1), X(G.t1) - X(G.t0), Y(G.h0) - Y(G.h1)); c.clip(); c.beginPath(); c.moveTo(X(l[0][0]), Y(l[0][1])); c.lineTo(X(l[1][0]), Y(l[1][1])); c.stroke(); c.restore(); }
    }
    /* Outline the places where the model changes its mind (probability crosses one half). */
    function edge(c, ink) {
      const P = state.prob, dx = (X(G.t1) - X(G.t0)) / G.nt, dy = (Y(G.h0) - Y(G.h1)) / G.nh;
      c.strokeStyle = ink; c.lineWidth = 1.6; c.beginPath();
      for (let j = 0; j < G.nh; j++) for (let i = 0; i < G.nt; i++) {
        const s = P[j * G.nt + i] > 0.5, x = X(G.t0) + i * dx, y = Y(G.h0) - (j + 1) * dy;
        if (i + 1 < G.nt && s !== P[j * G.nt + i + 1] > 0.5) { c.moveTo(x + dx, y); c.lineTo(x + dx, y + dy); }
        if (j + 1 < G.nh && s !== P[(j + 1) * G.nt + i] > 0.5) { c.moveTo(x, y); c.lineTo(x + dx, y); }
      }
      c.stroke();
    }
    function at(e) {
      const b = canvas.getBoundingClientRect(), x = e.clientX - b.left, y = e.clientY - b.top;
      const t = G.t0 + ((x - M.l) / (w - M.l - M.r)) * (G.t1 - G.t0), v = G.h0 + ((h - M.b - y) / (h - M.t - M.b)) * (G.h1 - G.h0);
      return t >= G.t0 && t <= G.t1 && v >= G.h0 && v <= G.h1 ? { t, v, x, y } : null;
    }
    canvas.addEventListener("pointermove", (e) => {
      const q = at(e);
      if (!q) { tip.style.display = "none"; return; }
      let says = state.say ? state.say(q.t, q.v) : null;
      if (says == null && state.prob) {
        const i = Math.min(G.nt - 1, Math.round(((q.t - G.t0) / (G.t1 - G.t0)) * (G.nt - 1))), j = Math.min(G.nh - 1, Math.round(((q.v - G.h0) / (G.h1 - G.h0)) * (G.nh - 1)));
        const p = state.prob[j * G.nt + i];
        says = state.hard ? (p > 0.5 ? "Model says snow" : "Model says rain") : `Model: ${pct(p, 0)} chance of snow`;
      }
      tip.innerHTML = `${deg(q.t)}, ${Math.round(q.v)}% humidity<br><strong>${says}</strong>`;
      tip.style.display = "block";
      tip.style.left = Math.min(Math.max(q.x, 80), w - 80) + "px"; tip.style.top = q.y + (q.y < 80 ? 22 : -56) + "px";
    });
    canvas.addEventListener("pointerleave", () => { tip.style.display = "none"; });
    redraw.add(draw);
    new ResizeObserver(draw).observe(box);
    return { state, draw, at, canvas };
  }

  // ------------------------------------------------------------------ small SVG charts
  /* The drawing is as wide as the space it gets, so the letters keep their size on a phone. */
  function chart(plot, { w = Math.min(680, Math.max(300, plot.clientWidth || 620)), h = 400, l = 52, r = 14, t = 14, b = 44, x0, x1, y0 = 0, y1 = 1, label }) {
    if (w < 460) h = Math.round(h * 0.8);
    const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    svg.setAttribute("viewBox", `0 0 ${w} ${h}`); svg.setAttribute("class", "lab-svg"); svg.setAttribute("role", "img"); svg.setAttribute("aria-label", label);
    plot.append(svg);
    const X = (v) => l + ((v - x0) / (x1 - x0)) * (w - l - r), Y = (v) => h - b - ((v - y0) / (y1 - y0)) * (h - t - b);
    const axis = (xt, yt, xl, yl, fx = String, fy = String) =>
      yt.map((v) => `<line class="grid" x1="${l}" x2="${w - r}" y1="${Y(v)}" y2="${Y(v)}"/><text class="tick" x="${l - 8}" y="${Y(v) + 4}" text-anchor="end">${fy(v)}</text>`).join("") +
      xt.map((v) => `<text class="tick" x="${X(v)}" y="${h - b + 18}" text-anchor="middle">${fx(v).replace("-", "−")}</text>`).join("") +
      `<text class="name" x="${(l + w - r) / 2}" y="${h - 6}" text-anchor="middle">${xl}</text><text class="name" transform="translate(13 ${(h - b + t) / 2}) rotate(-90)" text-anchor="middle">${yl}</text>`;
    return { svg, X, Y, axis, w, h, l, r, t, b }; // h may be smaller than asked
  }
  const path = (pts) => "M" + pts.map((p) => p[0].toFixed(1) + " " + p[1].toFixed(1)).join("L");

  // ------------------------------------------------------------------ the widgets
  const widgets = {
    /* Lesson 1: move the line yourself. */
    line(root, lab) {
      const { plot, side } = frame(root, "Draw the line between rain and snow");
      const m = map(plot, lab, "Scatter plot of rain and snow hours by temperature and humidity, with a line you can move");
      m.state.points = lab.train_points;
      let cut = 3, tilt = 0, best = 0;
      const say = bubble(side);
      const c = slider(side, "Snow below", { min: -3, max: 6, step: 0.1, value: cut, show: deg }, (v) => { cut = v; go(); });
      const k = slider(side, "Lean for dry air", { min: 0, max: 1.5, step: 0.05, value: tilt, show: (v) => v.toFixed(2) }, (v) => { tilt = v; go(); });
      const put = tiles(side, ["Right", "Snow missed", "False snow"]);
      button(side, "Show the best straight cut", () => { cut = lab.comparison.cutoff; tilt = 0; c.set(cut); k.set(0); go(); });
      let drag = false;
      const move = (e) => { const q = m.at(e); if (q) { cut = Math.round((q.t - (tilt * (90 - q.v)) / 10) * 10) / 10; cut = Math.min(6, Math.max(-3, cut)); c.set(cut); go(); } };
      m.canvas.style.cursor = "ew-resize"; m.canvas.style.touchAction = "pan-y";
      m.canvas.addEventListener("pointerdown", (e) => { drag = true; m.canvas.setPointerCapture(e.pointerId); move(e); });
      m.canvas.addEventListener("pointermove", (e) => drag && move(e));
      for (const ev of ["pointerup", "pointercancel"]) m.canvas.addEventListener(ev, () => { drag = false; });
      const G = lab.grid, prob = new Float32Array(G.nt * G.nh);
      m.state.hard = true; m.state.prob = prob;
      function go() {
        for (let j = 0; j < G.nh; j++) for (let i = 0; i < G.nt; i++)
          prob[j * G.nt + i] = math.lineSaysSnow(G.t0 + (i / (G.nt - 1)) * (G.t1 - G.t0), G.h0 + (j / (G.nh - 1)) * (G.h1 - G.h0), cut, tilt) ? 1 : 0;
        const n = math.count(lab.train_points, (t, h) => math.lineSaysSnow(t, h, cut, tilt)), a = math.accuracy(n);
        best = Math.max(best, a);
        put([pct(a), n.fn, n.fp]);
        say(a > 0.9145 ? "That's about the best any straight line can do here. Leaning it hardly matters: <strong>temperature does nearly all the work</strong>."
          : a > 0.9 ? "Very good! One simple line already gets about nine hours out of ten right."
          : cut > 2 ? "Too warm: look at all the rain you are calling snow. Drag the line to the left."
          : cut < -0.5 ? "Too cold: now you are missing real snow. Drag the line to the right."
          : `Getting there. Your best so far is <strong>${pct(best)}</strong>.`);
        m.draw();
      }
      go();
    },

    /* Lesson 2: fit the S-curve by hand. */
    curve(root, lab) {
      const { plot, side } = frame(root, "Fit a logistic curve by hand");
      const L = lab.logistic, c = chart(plot, { x0: -3, x1: 6, label: "Share of snow hours at each temperature, with a logistic curve you can move" });
      const best = { mid: -L.a / L.b, steep: -L.b }, bestLoss = math.logLoss(lab.train_points, L.a, L.b);
      let mid = 3, steep = 0.8;
      const say = bubble(side);
      const s1 = slider(side, "Where it crosses 50%", { min: -2, max: 5, step: 0.05, value: mid, show: deg }, (v) => { mid = v; go(); });
      const s2 = slider(side, "How steep", { min: 0.2, max: 6, step: 0.05, value: steep, show: (v) => v.toFixed(2) }, (v) => { steep = v; go(); });
      const put = tiles(side, ["Your loss", "Best loss"]);
      button(side, "Let the computer fit it", () => { mid = best.mid; steep = best.steep; s1.set(mid); s2.set(steep); go(); });
      const base = c.axis([-3, -2, -1, 0, 1, 2, 3, 4, 5, 6], [0, 0.25, 0.5, 0.75, 1], "Temperature (°C)", "Chance of snow", String, (v) => pct(v, 0));
      const dots = L.bins.map(([t, p, n]) => `<circle class="dot" cx="${c.X(t)}" cy="${c.Y(p)}" r="${(3 + Math.sqrt(n) / 2.2).toFixed(1)}"><title>${deg(t)}: ${pct(p, 0)} snow in ${n} hours</title></circle>`).join("");
      function go() {
        const pts = Array.from({ length: 91 }, (_, i) => { const t = -3 + i / 10; return [c.X(t), c.Y(math.sigmoid(steep * (mid - t)))]; });
        const loss = math.logLoss(lab.train_points, steep * mid, -steep);
        c.svg.innerHTML = base + `<line class="half" x1="${c.X(mid)}" x2="${c.X(mid)}" y1="${c.Y(0)}" y2="${c.Y(0.5)}"/>` + dots + `<path class="curve" d="${path(pts)}"/><circle class="knob" cx="${c.X(mid)}" cy="${c.Y(0.5)}" r="7"/>`;
        put([loss.toFixed(3), bestLoss.toFixed(3)]);
        const gap = loss - bestLoss;
        say(gap < 0.003 ? "That's the same answer the computer finds: the curve with the <strong>smallest loss</strong>."
          : gap < 0.05 ? "So close! Small moves now: first the crossing point, then the steepness."
          : mid > 1.5 ? "The curve is too far to the right: it promises snow in warm air. Slide the crossing point left."
          : mid < -0.5 ? "The curve is too far to the left: it doubts snow even when it is freezing."
          : steep < 1.2 ? "The crossing point is fine. Now make the curve <strong>steeper</strong>: the change is quick in real life."
          : "Good shape. Keep the loss going down.");
      }
      go();
    },

    /* Lesson 4: multiply the evidence. */
    evidence(root, lab) {
      const { plot, side } = frame(root, "Naive Bayes, one piece of evidence at a time");
      const nb = lab.bayes;
      let t = 0.5, h = 80;
      const panel = (title, i, x0, x1, ticks, unit) => {
        const top = 1.12 * Math.max(...[0, 1].map((c) => 1 / Math.sqrt(2 * Math.PI * nb.var[c][i])));
        plot.append(el("h4", "lab-h", title));
        const c = chart(plot, { h: 200, t: 8, x0, x1, y1: top, label: `${title}: one bell curve for rain and one for snow` });
        const bell = (k) => Array.from({ length: 121 }, (_, q) => { const x = x0 + (q / 120) * (x1 - x0); return [c.X(x), c.Y(math.density(x, nb.mean[k][i], nb.var[k][i]))]; });
        const area = [0, 1].map((k) => `<path class="bell ${k ? "snow" : "rain"}" d="${path(bell(k))}L${c.X(x1)} ${c.Y(0)}L${c.X(x0)} ${c.Y(0)}Z"/>`).join("");
        const names = [0, 1].map((k) => { const x = Math.min(x1, Math.max(x0, nb.mean[k][i])); return `<text class="name" x="${c.X(x)}" y="${c.Y(0) - 10}" text-anchor="middle">${k ? "snow" : "rain"}</text>`; });
        if (i === 1) names.length = 0; // the humidity curves overlap; the key above the graph names them
        const base = c.axis(ticks, [], unit, "How common");
        return (x) => { c.svg.innerHTML = base + area + names.join("") + `<line class="marker" x1="${c.X(x)}" x2="${c.X(x)}" y1="${c.Y(0)}" y2="${c.t}"/>` + [0, 1].map((k) => `<circle class="spot ${k ? "snow" : "rain"}" cx="${c.X(x)}" cy="${c.Y(math.density(x, nb.mean[k][i], nb.var[k][i]))}" r="6"/>`).join(""); };
      };
      plot.append(el("div", "lab-key", KEY));
      const a = panel("Evidence 1: temperature", 0, -3, 6, [-3, -2, -1, 0, 1, 2, 3, 4, 5, 6], "Temperature (°C)");
      const b = panel("Evidence 2: humidity", 1, 45, 100, [50, 60, 70, 80, 90, 100], "Relative humidity (%)");
      const say = bubble(side);
      slider(side, "Temperature", { min: -3, max: 6, step: 0.1, value: t, show: deg }, (v) => { t = v; go(); });
      slider(side, "Humidity", { min: 45, max: 100, step: 1, value: h, show: (v) => v + "%" }, (v) => { h = v; go(); });
      const bar = el("div", "lab-bar"); side.append(bar);
      const steps = el("table", "lab-steps"); side.append(steps);
      function go() {
        const r = math.bayes(nb, t, h); a(t); b(h);
        bar.innerHTML = `<div class="rain" style="width:${100 - 100 * r.snow}%"></div><div class="snow" style="width:${100 * r.snow}%"></div><p><span>rain ${pct(1 - r.snow, 0)}</span><span>snow ${pct(r.snow, 0)}</span></p>`;
        const f = (x) => (x >= 0.001 ? x.toFixed(3) : x.toExponential(0).replace("e-", "×10⁻").replace(/\d$/, (d) => "⁰¹²³⁴⁵⁶⁷⁸⁹"[d]));
        steps.innerHTML = `<tr><th></th><th>rain</th><th>snow</th></tr><tr><td>Start (how common)</td><td>${f(nb.prior[0])}</td><td>${f(nb.prior[1])}</td></tr><tr><td>× temperature</td><td>${f(r.like[0][0])}</td><td>${f(r.like[1][0])}</td></tr><tr><td>× humidity</td><td>${f(r.like[0][1])}</td><td>${f(r.like[1][1])}</td></tr><tr class="sum"><td>= result</td><td>${f(r.score[0])}</td><td>${f(r.score[1])}</td></tr>`;
        const push = r.like[1][1] / r.like[0][1];
        say(r.snow > 0.9 ? "Both pieces of evidence agree: <strong>snow</strong>." : r.snow < 0.1 ? "This is <strong>rain</strong>, and the evidence is strong."
          : `A close call. At this temperature, ${push > 1.15 ? "the dry air tips it towards snow" : push < 0.87 ? "the humidity tips it towards rain" : "humidity doesn't help much"}. Try moving it.`);
      }
      go();
    },

    /* Lesson 7: choose the threshold. */
    threshold(root, lab) {
      const { plot, side } = frame(root, "Choose the threshold");
      const rows = lab.threshold.rows;
      const grid = el("div", "lab-confusion"); plot.append(grid);
      plot.append(el("h4", "lab-h", "Every threshold at once (the ROC curve)"));
      const c = chart(plot, { h: 330, x0: 0, x1: 1, label: "ROC curve: snow caught against false alarms" });
      const say = bubble(side);
      slider(side, "Say snow when the chance is at least", { min: 1, max: 99, step: 1, value: 50, show: (v) => v + "%" }, go);
      const put = tiles(side, ["Accuracy", "Precision", "Recall"]);
      const xy = rows.map(([, tp, fp, fn, tn]) => [c.X(fp / (fp + tn)), c.Y(tp / (tp + fn))]);
      const base = c.axis([0, 0.25, 0.5, 0.75, 1], [0, 0.25, 0.5, 0.75, 1], "Rain hours wrongly called snow", "Snow hours caught", (v) => pct(v, 0), (v) => pct(v, 0)) +
        `<line class="half" x1="${c.X(0)}" y1="${c.Y(0)}" x2="${c.X(1)}" y2="${c.Y(1)}"/><text class="tick" x="${c.X(0.62)}" y="${c.Y(0.52)}">guessing</text><path class="curve" d="${path([[c.X(1), c.Y(1)], ...xy, [c.X(0), c.Y(0)]])}"/>`;
      function go(v) {
        const [, tp, fp, fn, tn] = rows[v - 1], p = tp / (tp + fp), r = tp / (tp + fn);
        grid.innerHTML = `<span></span><b>Model says snow</b><b>Model says rain</b><b>It was snow</b><div class="ok"><strong>${tp}</strong>snow caught</div><div class="no"><strong>${fn}</strong>snow missed</div><b>It was rain</b><div class="no"><strong>${fp}</strong>false alarms</div><div class="ok"><strong>${tn}</strong>rain, correct</div>`;
        c.svg.innerHTML = base + `<circle class="knob" cx="${xy[v - 1][0]}" cy="${xy[v - 1][1]}" r="8"/>`;
        put([pct((tp + tn) / (tp + fp + fn + tn)), tp + fp ? pct(p) : "–", pct(r)]);
        say(v < 20 ? "A careful city: it sends the snow ploughs out often. Little snow is missed, but there are <strong>more false alarms</strong>."
          : v > 80 ? "A strict model: when it says snow, believe it. But it <strong>misses more real snow</strong>."
          : "Around the middle, the two kinds of mistake are balanced. Is that what a plough driver would want?");
      }
      go(50);
    },

    /* Lesson 8: the date trick. */
    split(root, lab) {
      const { plot, side } = frame(root, "The same model, tested two ways");
      let how = "random";
      const say = bubble(side), floor = 1 - lab.counts.snow;
      choice(side, "How should we test it?", [["random", "Random hours"], ["winters", "Winters it has never seen"]], how, (v) => { how = v; go(); });
      side.append(el("p", "lab-note", `Dashed line: always answering “rain” gets ${pct(floor)}.`));
      const bars = el("div", "lab-bars"); plot.append(el("h4", "lab-h", "Random Forest: share of hours it gets right"), bars);
      bars.innerHTML = lab.split.map((r) => `<div class="row"><span class="what">${r.name}</span><div class="track"><div class="fill"></div><i style="left:${100 * floor}%"></i></div><span class="num"></span></div>`).join("");
      function go() {
        [...bars.children].forEach((row, i) => { const v = lab.split[i][how]; row.querySelector(".fill").style.width = 100 * v + "%"; row.querySelector(".num").textContent = pct(v); });
        say(how === "random" ? `Look at the first bar. A model that knows <strong>only the date</strong>, no weather at all, scores ${pct(lab.split[0].random, 0)}. Suspicious? Now test it on new winters.`
          : `There it is: ${pct(lab.split[0].winters, 0)}, the same as always saying “rain”. It had only <strong>memorised which days it snowed</strong>.`);
      }
      go();
    },

    /* Lesson 8: every model side by side. */
    compare(root, lab) {
      root.innerHTML = "";
      const plot = el("div", "lab-plot wide"); root.append(plot);
      const rows = lab.comparison.rows, H = 42 * rows.length + 60;
      plot.append(el("div", "lab-key", `<span><svg viewBox="0 0 12 12"><circle cx="6" cy="6" r="4" fill="var(--lab-surface)" stroke="var(--lab-ink)" stroke-width="2"/></svg>tested on random hours</span><span><svg viewBox="0 0 12 12"><circle cx="6" cy="6" r="5" fill="var(--lab-accent)"/></svg>tested on unseen winters</span>`));
      const small = plot.clientWidth < 560, c = chart(plot, { h: H, w: Math.min(880, Math.max(300, plot.clientWidth)), l: small ? 150 : 190, t: 6, b: 46, x0: 0.89, x1: 0.94, y0: 0, y1: rows.length, label: "Accuracy of each model under random and unseen-winter testing" });
      const ticks = small ? [0.89, 0.91, 0.93] : [0.89, 0.9, 0.91, 0.92, 0.93, 0.94];
      c.svg.innerHTML = ticks.map((v) => `<line class="grid" x1="${c.X(v)}" x2="${c.X(v)}" y1="${c.t}" y2="${c.h - c.b}"/><text class="tick" x="${c.X(v)}" y="${c.h - c.b + 18}" text-anchor="middle">${pct(v, 0)}</text>`).join("") +
        `<text class="name" x="${(c.l + c.w - c.r) / 2}" y="${c.h - 6}" text-anchor="middle">${small ? "Correct hours (from 89%)" : "Hours classified correctly (the axis starts at 89%)"}</text>` +
        rows.map((r, i) => { const y = c.Y(rows.length - i - 0.5); return `<g><title>${r.name}: random hours ${pct(r.random)}, unseen winters ${pct(r.winters)}</title><rect x="0" y="${y - 20}" width="${c.w}" height="40" fill="transparent"/><text class="name" x="${c.l - 14}" y="${y + 4}" text-anchor="end">${r.name.replace(" (temperature only)", "")}</text><line class="link" x1="${c.X(r.random)}" x2="${c.X(r.winters)}" y1="${y}" y2="${y}"/><circle class="open" cx="${c.X(r.random)}" cy="${y}" r="5.5"/><circle class="solid" cx="${c.X(r.winters)}" cy="${y}" r="6"/></g>`; }).join("");
    },
  };

  /* Lessons 3, 5 and 6: pick a setting, see the map and the two scores. */
  const explorers = {
    knn: {
      title: "K-nearest neighbours", label: "Neighbours asked (k)", show: (r) => r.k, start: 0,
      say: (r, i) => i < 2 ? "With one neighbour the map is full of tiny islands. It learns every odd hour <strong>by heart</strong>."
        : i < 4 ? "Better: the islands are melting away. Watch the second score rise while the first one falls."
        : i < 8 ? "This is the sweet spot. A smooth border, and it works as well on new winters as on the old ones."
        : "Now each answer averages hundreds of hours. Too many opinions, and the border gets <strong>too simple</strong>.",
    },
    tree: {
      title: "One decision tree", label: "Questions in a row (depth)", show: (r) => r.depth, start: 2,
      say: (r, i) => i < 2 ? "One question is enough to draw a straight cut: is it colder than about 0.7 °C?"
        : i === 2 ? "Three questions, and a small step appears in the border. This is the best tree on new winters."
        : i < 6 ? "More questions, more corners. The training score keeps rising. Does the other one?"
        : "The tree is now drawing boxes around single hours. <strong>Great memory, poor judgement.</strong>",
    },
    forest: {
      title: "Random Forest", label: "Trees that vote", show: (r) => r.trees, start: 0,
      say: (r, i) => i === 0 ? "One deep tree alone: hard blocks and very sure of itself."
        : i < 3 ? "A few trees vote, and the blocks begin to blur."
        : "Many trees give smoother answers, but with only two measurements they still remember too much. <strong>More trees do not cure everything.</strong>",
    },
    svm: {
      title: "Support vector machine", label: "How local (gamma)", show: (r) => r.gamma, start: 0, hard: true,
      say: (r, i) => i < 2 ? "A stiff road: almost a straight line between the two sides."
        : i < 6 ? "The road bends a little where the data asks for it. These are the best scores on new winters."
        : "Too local: every small group gets its own private island.",
    },
    boosting: {
      title: "Gradient boosting", label: "Small trees added", show: (r) => r.rounds, start: 0,
      say: (r, i) => i === 0 ? "One tiny tree, taking one careful step. It still says “rain” everywhere."
        : i < 3 ? "Each new tree works on the mistakes left by the others. The border appears quickly."
        : i < 6 ? "Good. From here, more trees change little on new winters."
        : "The first score keeps climbing, the second one doesn't. It is now correcting <strong>noise</strong>.",
    },
  };
  function explorer(root, lab, key) {
    const cfg = explorers[key], rows = lab[key], { plot, side } = frame(root, cfg.title);
    const m = map(plot, lab, `${cfg.title}: map of what the model says for each temperature and humidity`);
    m.state.hard = cfg.hard;
    let i = cfg.start, shown = "train";
    const say = bubble(side);
    slider(side, cfg.label, { min: 0, max: rows.length - 1, step: 1, value: i, show: (v) => String(cfg.show(rows[v])) }, (v) => { i = v; go(); });
    const put = tiles(side, ["Winters it studied", "New winters"]);
    choice(side, "Dots on the map", [["train", "studied"], ["test", "new"]], shown, (v) => { shown = v; go(); });
    function go() {
      const r = rows[i];
      m.state.prob = r.p || (r.p = math.decode(r.grid));
      m.state.points = shown === "train" ? lab.train_points : lab.test_points;
      put([pct(r.train), pct(r.test)]); say(cfg.say(r, i)); m.draw();
    }
    go();
  }

  // ------------------------------------------------------------------ start
  function start() {
    const roots = [...document.querySelectorAll("[data-lab]")];
    if (!roots.length) return;
    fetch(here + "data/lab.json").then((r) => { if (!r.ok) throw new Error(r.status); return r.json(); }).then((lab) => {
      for (const root of roots) { const k = root.dataset.lab; if (widgets[k]) widgets[k](root, lab); else explorer(root, lab, k); root.classList.add("ready"); }
    }).catch(() => { for (const root of roots) root.insertAdjacentHTML("beforeend", "<p>The live graph could not load. The picture and the text below tell the same story.</p>"); });
    new MutationObserver(() => requestAnimationFrame(() => redraw.forEach((f) => f()))).observe(document.body, { attributes: true, attributeFilter: ["class"] });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start); else start();
})();
