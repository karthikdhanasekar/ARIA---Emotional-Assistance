// dashboard.js
// Fetches emotional data and renders the dashboard — no external chart libraries.

(function () {
  "use strict";

  const REFRESH_INTERVAL = 8000; // auto-refresh every 8 seconds

  const EMOTION_EMOJI = {
    anxiety:    "😰", sadness:   "😢", anger:     "😠",
    fear:       "😨", happiness: "😊", grief:     "💔",
    burnout:    "😮‍💨", heartbreak:"💔", loneliness:"😶",
    self_doubt: "😔", frustration:"😤", confusion: "😕",
    pride:      "🥹", neutral:   "😐", venting:   "💬",
    seeking_support: "🤝", overthinking: "🌀", crisis: "🆘",
  };

  const DIMENSION_COLORS = {
    anxiety:   "#f59e0b",
    sadness:   "#6366f1",
    anger:     "#ef4444",
    fear:      "#8b5cf6",
    happiness: "#22c55e",
    neutral:   "#64748b",
  };

  let currentData = null;
  let autoRefreshTimer = null;

  // ── fetch data and render ─────────────────────────────────────────────────

  async function fetchAndRender() {
    try {
      const res = await fetch("/api/dashboard");
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      currentData = data;
      render(data);
      document.getElementById("statusMsg").textContent =
        data.total_messages > 0
          ? `Analyzing ${data.total_messages} message${data.total_messages !== 1 ? "s" : ""}`
          : "No messages yet — start chatting!";
      document.getElementById("lastUpdated").textContent =
        `Last updated: ${data.timestamp}`;
    } catch (e) {
      document.getElementById("statusMsg").textContent =
        "Could not load data. Is the server running?";
    }
  }

  function render(data) {
    renderScoreBars(data.scores);
    renderDominant(data.dominant);
    renderTotalMessages(data.total_messages);
    renderRadar(data.scores);
    renderSuggestions(data.suggestions);
    renderTimeline(data.timeline);
  }

  // ── score bars ───────────────────────────────────────────────────────────

  function renderScoreBars(scores) {
    const container = document.getElementById("scoreBars");
    const dims = ["anxiety", "sadness", "anger", "fear", "happiness", "neutral"];
    container.innerHTML = "";

    dims.forEach(dim => {
      const val = scores[dim] || 0;
      const row = document.createElement("div");
      row.className = "score-row";
      row.innerHTML = `
        <div class="score-row-header">
          <span class="score-label">${EMOTION_EMOJI[dim] || ""} ${dim}</span>
          <span class="score-value">${val.toFixed(1)}%</span>
        </div>
        <div class="score-track">
          <div class="score-fill fill-${dim}" style="width: 0%" data-target="${val}"></div>
        </div>`;
      container.appendChild(row);
    });

    // animate bars after render
    requestAnimationFrame(() => {
      container.querySelectorAll(".score-fill").forEach(el => {
        el.style.width = el.dataset.target + "%";
      });
    });
  }

  // ── dominant badge ────────────────────────────────────────────────────────

  function renderDominant(dominant) {
    const el = document.getElementById("dominantBadge");
    const emoji = EMOTION_EMOJI[dominant] || "🧠";
    el.textContent = `${emoji} ${dominant}`;

    // color the badge based on dimension
    const colorMap = {
      anxiety: "#f59e0b", sadness: "#6366f1", anger: "#ef4444",
      fear: "#8b5cf6", happiness: "#22c55e", pride: "#22c55e",
      grief: "#4f46e5", burnout: "#d97706", heartbreak: "#dc2626",
      loneliness: "#7c3aed", self_doubt: "#b91c1c",
    };
    const color = colorMap[dominant] || "#818cf8";
    el.style.background = `${color}22`;
    el.style.color = color;
  }

  function renderTotalMessages(n) {
    document.getElementById("totalMessages").textContent =
      `Based on ${n} message${n !== 1 ? "s" : ""}`;
  }

  // ── radar chart (pure canvas, no library) ────────────────────────────────

  function renderRadar(scores) {
    const canvas = document.getElementById("radarChart");
    const ctx = canvas.getContext("2d");
    const W = canvas.width;
    const H = canvas.height;
    const cx = W / 2;
    const cy = H / 2;
    const R = Math.min(W, H) / 2 - 36;

    ctx.clearRect(0, 0, W, H);

    const dims = ["anxiety", "sadness", "anger", "fear", "happiness", "neutral"];
    const n = dims.length;
    const angleStep = (Math.PI * 2) / n;
    const startAngle = -Math.PI / 2;

    // draw background rings
    const rings = [20, 40, 60, 80, 100];
    rings.forEach(ring => {
      ctx.beginPath();
      for (let i = 0; i < n; i++) {
        const angle = startAngle + i * angleStep;
        const r = (ring / 100) * R;
        const x = cx + r * Math.cos(angle);
        const y = cy + r * Math.sin(angle);
        i === 0 ? ctx.moveTo(x, y) : ctx.lineTo(x, y);
      }
      ctx.closePath();
      ctx.strokeStyle = "rgba(255,255,255,0.06)";
      ctx.lineWidth = 1;
      ctx.stroke();
    });

    // draw axis lines
    dims.forEach((_, i) => {
      const angle = startAngle + i * angleStep;
      ctx.beginPath();
      ctx.moveTo(cx, cy);
      ctx.lineTo(cx + R * Math.cos(angle), cy + R * Math.sin(angle));
      ctx.strokeStyle = "rgba(255,255,255,0.08)";
      ctx.lineWidth = 1;
      ctx.stroke();
    });

    // draw data polygon
    ctx.beginPath();
    dims.forEach((dim, i) => {
      const angle = startAngle + i * angleStep;
      const val = (scores[dim] || 0) / 100;
      const r = val * R;
      const x = cx + r * Math.cos(angle);
      const y = cy + r * Math.sin(angle);
      i === 0 ? ctx.moveTo(x, y) : ctx.lineTo(x, y);
    });
    ctx.closePath();

    // fill with gradient
    const grad = ctx.createRadialGradient(cx, cy, 0, cx, cy, R);
    grad.addColorStop(0, "rgba(99,102,241,0.5)");
    grad.addColorStop(1, "rgba(99,102,241,0.08)");
    ctx.fillStyle = grad;
    ctx.fill();
    ctx.strokeStyle = "#6366f1";
    ctx.lineWidth = 2;
    ctx.stroke();

    // draw data points
    dims.forEach((dim, i) => {
      const angle = startAngle + i * angleStep;
      const val = (scores[dim] || 0) / 100;
      const r = val * R;
      const x = cx + r * Math.cos(angle);
      const y = cy + r * Math.sin(angle);

      ctx.beginPath();
      ctx.arc(x, y, 4, 0, Math.PI * 2);
      ctx.fillStyle = DIMENSION_COLORS[dim] || "#818cf8";
      ctx.fill();
    });

    // draw labels
    ctx.font = "11px 'Segoe UI', system-ui, sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    dims.forEach((dim, i) => {
      const angle = startAngle + i * angleStep;
      const labelR = R + 22;
      const x = cx + labelR * Math.cos(angle);
      const y = cy + labelR * Math.sin(angle);
      const emoji = EMOTION_EMOJI[dim] || "";
      ctx.fillStyle = "#8892a4";
      ctx.fillText(`${emoji} ${dim}`, x, y);
    });
  }

  // ── suggestions ──────────────────────────────────────────────────────────

  function renderSuggestions(suggestions) {
    const list = document.getElementById("suggestionList");
    list.innerHTML = "";

    if (!suggestions || suggestions.length === 0) {
      list.innerHTML = '<li class="empty-state">Chat first to get personalised suggestions.</li>';
      return;
    }

    suggestions.forEach((s, i) => {
      const li = document.createElement("li");
      li.className = "suggestion-item";
      li.innerHTML = `<span class="suggestion-num">${i + 1}</span><span>${s}</span>`;
      list.appendChild(li);
    });
  }

  // ── timeline ─────────────────────────────────────────────────────────────

  function renderTimeline(timeline) {
    const wrap = document.getElementById("timelineWrap");
    wrap.innerHTML = "";

    if (!timeline || timeline.length === 0) {
      wrap.innerHTML = '<div class="empty-state">No messages yet.</div>';
      return;
    }

    timeline.forEach(entry => {
      const emotion = entry.emotion || "neutral";
      const emoji = EMOTION_EMOJI[emotion] || "🧠";
      const dot = document.createElement("div");
      dot.className = "timeline-dot";
      dot.title = `#${entry.index}: ${emotion}\n"${entry.user}"`;
      dot.innerHTML = `
        <div class="timeline-circle em-${emotion.replace("_", "_")}" title="${emotion}">
          ${emoji}
        </div>
        <span class="timeline-index">#${entry.index}</span>`;
      wrap.appendChild(dot);
    });
  }

  // ── refresh button ────────────────────────────────────────────────────────

  document.getElementById("refreshBtn").addEventListener("click", () => {
    fetchAndRender();
  });

  // ── auto-refresh ──────────────────────────────────────────────────────────

  function startAutoRefresh() {
    autoRefreshTimer = setInterval(fetchAndRender, REFRESH_INTERVAL);
  }

  // ── init ─────────────────────────────────────────────────────────────────

  fetchAndRender();
  startAutoRefresh();

  // refresh radar on window resize
  window.addEventListener("resize", () => {
    if (currentData) renderRadar(currentData.scores);
  });

})();
