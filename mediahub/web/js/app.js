/* MediaHub Downloader - frontend controller */
(() => {
  "use strict";

  const $ = (sel) => document.querySelector(sel);

  const QUALITIES = {
    mp4: [
      ["best", "Best available"],
      ["2160", "2160p (4K)"],
      ["1440", "1440p (2K)"],
      ["1080", "1080p (Full HD)"],
      ["720", "720p (HD)"],
      ["480", "480p"],
      ["360", "360p"],
    ],
    mp3: [
      ["320", "320 kbps"],
      ["192", "192 kbps"],
      ["128", "128 kbps"],
    ],
  };

  const state = {
    mediaType: "mp4",
    meta: null,
    jobs: [],
    filter: "active",
    config: null,
    folderPath: "",
    timer: { enabled: false, remaining_seconds: -1, extendable: false },
    lastTick: Date.now(),
    lastRemaining: -1,
  };

  /* ---------- helpers ---------- */
  const api = async (path, options = {}) => {
    const res = await fetch(path, {
      headers: { "Content-Type": "application/json" },
      ...options,
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.error || `Request failed (${res.status})`);
    return data;
  };

  const escapeHtml = (str) => {
    const div = document.createElement("div");
    div.textContent = str == null ? "" : String(str);
    return div.innerHTML;
  };

  const toast = (message, kind = "") => {
    const el = document.createElement("div");
    el.className = `toast ${kind}`;
    el.textContent = message;
    $("#toasts").appendChild(el);
    setTimeout(() => {
      el.style.opacity = "0";
      setTimeout(() => el.remove(), 250);
    }, 3600);
  };

  const fmtBytes = (bytes) => {
    if (!bytes) return "";
    const units = ["B", "KB", "MB", "GB", "TB"];
    let b = Number(bytes);
    let i = 0;
    while (b >= 1024 && i < units.length - 1) {
      b /= 1024;
      i += 1;
    }
    return `${b.toFixed(1)} ${units[i]}`;
  };

  const fmtDuration = (text) => text || "—";

  /* ---------- theme ---------- */
  const applyTheme = (theme) => {
    document.documentElement.setAttribute("data-theme", theme);
    localStorage.setItem("mediahub-theme", theme);
  };
  $("#themeBtn").addEventListener("click", () => {
    const next = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
    applyTheme(next);
  });
  applyTheme(localStorage.getItem("mediahub-theme") || "dark");

  /* ---------- quality select ---------- */
  const populateQuality = () => {
    const select = $("#qualitySelect");
    select.innerHTML = "";
    QUALITIES[state.mediaType].forEach(([value, label]) => {
      const opt = document.createElement("option");
      opt.value = value;
      opt.textContent = label;
      select.appendChild(opt);
    });
  };

  $("#typeToggle").addEventListener("click", (event) => {
    const btn = event.target.closest(".seg");
    if (!btn) return;
    state.mediaType = btn.dataset.type;
    document.querySelectorAll(".seg").forEach((s) => s.classList.toggle("active", s === btn));
    populateQuality();
  });

  /* ---------- analyze ---------- */
  const setAnalyzeMsg = (text, kind = "info") => {
    const el = $("#analyzeMsg");
    if (!text) {
      el.classList.add("hidden");
      return;
    }
    el.textContent = text;
    el.className = `inline-msg ${kind}`;
  };

  const renderMeta = (info) => {
    state.meta = info;
    $("#metaTitle").textContent = info.title || "Untitled";
    $("#metaUploader").textContent = info.uploader || "Unknown uploader";
    $("#metaDuration").textContent = fmtDuration(info.duration_str);
    $("#metaViews").textContent = info.views ? `${Number(info.views).toLocaleString()} views` : "—";
    const thumb = $("#metaThumb");
    if (info.thumbnail) {
      thumb.src = info.thumbnail;
      thumb.style.display = "";
    } else {
      thumb.style.display = "none";
    }
    $("#metaCard").classList.remove("hidden");
  };

  const analyze = async () => {
    const url = $("#urlInput").value.trim();
    if (!url) {
      setAnalyzeMsg("Please paste a link first.", "error");
      return;
    }
    $("#analyzeBtn").disabled = true;
    setAnalyzeMsg("Analyzing…", "info");
    try {
      const info = await api("/api/analyze", {
        method: "POST",
        body: JSON.stringify({ url }),
      });
      renderMeta(info);
      setAnalyzeMsg("");
    } catch (err) {
      setAnalyzeMsg(err.message, "error");
      $("#metaCard").classList.add("hidden");
    } finally {
      $("#analyzeBtn").disabled = false;
    }
  };
  $("#analyzeBtn").addEventListener("click", analyze);
  $("#urlInput").addEventListener("keydown", (e) => {
    if (e.key === "Enter") analyze();
  });

  $("#pasteBtn").addEventListener("click", async () => {
    try {
      const text = await navigator.clipboard.readText();
      if (text) {
        $("#urlInput").value = text.trim();
        analyze();
      }
    } catch {
      toast("Clipboard access denied — paste manually.", "error");
    }
  });

  /* ---------- download ---------- */
  $("#downloadBtn").addEventListener("click", async () => {
    const url = $("#urlInput").value.trim();
    if (!url) {
      setAnalyzeMsg("Please paste a link first.", "error");
      return;
    }
    const payload = {
      url,
      media_type: state.mediaType,
      quality: $("#qualitySelect").value,
      output_path: $("#folderInput").value.trim() || undefined,
      title: state.meta?.title || "",
      thumbnail: state.meta?.thumbnail || null,
    };
    $("#downloadBtn").disabled = true;
    try {
      await api("/api/jobs", { method: "POST", body: JSON.stringify(payload) });
      toast("Download queued", "ok");
      refreshJobs();
    } catch (err) {
      toast(err.message, "error");
    } finally {
      $("#downloadBtn").disabled = false;
    }
  });

  /* ---------- jobs ---------- */
  const jobActions = (job) => {
    const id = job.id;
    const buttons = [];
    const action = (name, label, cls = "ghost-btn small") =>
      `<button class="${cls}" data-action="${name}" data-id="${id}">${label}</button>`;

    if (job.status === "queued" || job.status === "downloading") {
      buttons.push(action("pause", "Pause"));
    }
    if (job.status === "paused") buttons.push(action("resume", "Resume"));
    if (["queued", "downloading", "paused"].includes(job.status)) {
      buttons.push(action("cancel", "Cancel"));
    }
    if (job.status === "failed") buttons.push(action("retry", "Retry"));
    if (job.status === "completed") {
      buttons.push(`<a class="primary-btn small" href="/api/jobs/${id}/file">Download</a>`);
    }
    buttons.push(action("remove", "Remove"));
    return buttons.join("");
  };

  const renderJobs = () => {
    const list = $("#jobsList");
    let jobs = state.jobs;
    if (state.filter === "active") jobs = jobs.filter((j) => ["queued", "downloading", "paused"].includes(j.status));
    if (state.filter === "completed") jobs = jobs.filter((j) => j.status === "completed");

    if (!jobs.length) {
      list.innerHTML = `<div class="empty"><h3>Nothing here yet</h3><p>Your downloads will appear here.</p></div>`;
      return;
    }

    list.innerHTML = jobs
      .map((job) => {
        const title = job.title || job.url;
        const meta = [];
        meta.push(`<span class="pill ${job.status}">${job.status}</span>`);
        meta.push(`<span class="pill type">${job.media_type.toUpperCase()}</span>`);
        if (job.status === "downloading") {
          if (job.speed) meta.push(`<span>${escapeHtml(job.speed)}</span>`);
          if (job.eta) meta.push(`<span>ETA ${escapeHtml(job.eta)}</span>`);
        }
        if (job.status === "failed" && job.error) {
          meta.push(`<span style="color:var(--danger)">${escapeHtml(job.error).slice(0, 80)}</span>`);
        }
        const thumb = job.thumbnail
          ? `<img class="job-thumb" src="${escapeHtml(job.thumbnail)}" alt="" loading="lazy" />`
          : `<div class="job-thumb"></div>`;
        return `
          <div class="job">
            <div class="job-top">
              ${thumb}
              <div class="job-info">
                <div class="job-title" title="${escapeHtml(title)}">${escapeHtml(title)}</div>
                <div class="job-meta">${meta.join("")}</div>
              </div>
            </div>
            <div class="progress"><span style="width:${job.progress || 0}%"></span></div>
            <div class="job-actions">${jobActions(job)}</div>
          </div>`;
      })
      .join("");
  };

  $("#jobsList").addEventListener("click", async (event) => {
    const btn = event.target.closest("button[data-action]");
    if (!btn) return;
    const { action, id } = btn.dataset;
    try {
      if (action === "remove") {
        await api(`/api/jobs/${id}`, { method: "DELETE" });
      } else {
        await api(`/api/jobs/${id}/${action}`, { method: "POST" });
      }
      refreshJobs();
    } catch (err) {
      toast(err.message, "error");
    }
  });

  $("#filterTabs").addEventListener("click", (event) => {
    const tab = event.target.closest(".tab");
    if (!tab) return;
    state.filter = tab.dataset.filter;
    document.querySelectorAll(".tab").forEach((t) => t.classList.toggle("active", t === tab));
    renderJobs();
  });

  $("#clearDoneBtn").addEventListener("click", async () => {
    try {
      await api("/api/jobs/clear-completed", { method: "POST" });
      refreshJobs();
    } catch (err) {
      toast(err.message, "error");
    }
  });

  const refreshJobs = async () => {
    try {
      const data = await api("/api/jobs");
      state.jobs = data.jobs || [];
      renderJobs();
    } catch (err) {
      /* silent */
    }
  };

  /* ---------- history ---------- */
  const renderHistory = async () => {
    try {
      const data = await api("/api/history");
      const rows = data.history || [];
      const list = $("#historyList");
      if (!rows.length) {
        list.innerHTML = `<div class="empty"><h3>No history</h3><p>Completed downloads are recorded here.</p></div>`;
        return;
      }
      list.innerHTML = rows
        .slice(0, 50)
        .map(
          (h) => `
          <div class="history-item">
            <div>
              <div class="h-title">${escapeHtml(h.title || h.url)}</div>
              <div class="h-sub">${escapeHtml((h.format || "").toUpperCase())} · ${escapeHtml(h.status)} · ${escapeHtml((h.url || "").slice(0, 60))}</div>
            </div>
            <span class="pill ${h.status}">${escapeHtml(h.status)}</span>
          </div>`
        )
        .join("");
    } catch {
      /* silent */
    }
  };

  $("#historyClearBtn").addEventListener("click", async () => {
    if (!confirm("Clear all download history?")) return;
    await api("/api/history", { method: "DELETE" });
    renderHistory();
    toast("History cleared", "ok");
  });

  $("#historyStatsBtn").addEventListener("click", async () => {
    try {
      const s = await api("/api/history/stats");
      toast(`Total: ${s.total_downloads} · Completed: ${s.completed_downloads} · Size: ${fmtBytes(s.total_size_bytes)}`, "ok");
    } catch (err) {
      toast(err.message, "error");
    }
  });

  /* ---------- folder picker ---------- */
  const loadFolders = async (path) => {
    const query = path ? `?path=${encodeURIComponent(path)}` : "";
    try {
      const data = await api(`/api/system/folders${query}`);
      state.folderPath = data.path || "";
      $("#folderCurrent").textContent = data.path || "";
      const list = $("#folderList");
      if (data.hosted) {
        list.innerHTML = `<div class="empty"><p>Folder browsing is disabled in hosted mode.</p></div>`;
        return;
      }
      list.innerHTML = (data.folders || [])
        .map(
          (f) =>
            `<div class="folder-item" data-path="${escapeHtml(f.path)}">📁 <span>${escapeHtml(f.name)}</span></div>`
        )
        .join("") || `<div class="empty"><p>No subfolders.</p></div>`;
      $("#folderUp").dataset.parent = data.parent || "";
    } catch (err) {
      toast(err.message, "error");
    }
  };

  $("#browseBtn").addEventListener("click", () => {
    $("#folderModal").classList.remove("hidden");
    loadFolders($("#folderInput").value.trim() || null);
  });
  $("#folderClose").addEventListener("click", () => $("#folderModal").classList.add("hidden"));
  $("#folderModal").addEventListener("click", (e) => {
    if (e.target.id === "folderModal") $("#folderModal").classList.add("hidden");
  });
  $("#folderUp").addEventListener("click", (e) => loadFolders(e.target.dataset.parent || null));
  $("#folderList").addEventListener("click", (e) => {
    const item = e.target.closest(".folder-item");
    if (item) loadFolders(item.dataset.path);
  });
  $("#folderSelect").addEventListener("click", async () => {
    try {
      const data = await api("/api/system/select-folder", {
        method: "POST",
        body: JSON.stringify({ path: state.folderPath }),
      });
      $("#folderInput").value = data.download_dir;
      $("#folderModal").classList.add("hidden");
      toast("Folder set", "ok");
    } catch (err) {
      toast(err.message, "error");
    }
  });

  /* ---------- timer ---------- */
  const renderTimer = () => {
    const pill = $("#timerPill");
    const t = state.timer;
    if (!t || !t.enabled || t.expired) {
      pill.classList.add("hidden");
      return;
    }
    // Smooth client-side countdown between server updates.
    const since = (Date.now() - state.lastTick) / 1000;
    const remaining = Math.max(0, Math.round(t.remaining_seconds - since));
    pill.classList.remove("hidden");
    const mm = String(Math.floor(remaining / 60)).padStart(2, "0");
    const ss = String(remaining % 60).padStart(2, "0");
    $("#timerText").textContent = `${mm}:${ss}`;
    pill.classList.toggle("warn", remaining <= 60 && remaining > 20);
    pill.classList.toggle("ok", remaining <= 20);
    $("#extendBtn").classList.toggle("hidden", !t.extendable);
    if (remaining <= 0) {
      pill.classList.add("hidden");
      showExpired();
    }
  };

  let expiredShown = false;
  const showExpired = () => {
    if (expiredShown) return;
    expiredShown = true;
    const overlay = document.createElement("div");
    overlay.className = "modal";
    overlay.innerHTML = `
      <div class="modal-card" style="text-align:center">
        <h3>Session ended</h3>
        <p style="color:var(--muted);margin:12px 0 18px">This demo instance self-destructed to stay free. Reload to start a fresh 2-minute session.</p>
        <button class="primary-btn" onclick="location.reload()">Start new session</button>
      </div>`;
    document.body.appendChild(overlay);
  };

  $("#extendBtn").addEventListener("click", async () => {
    try {
      const data = await api("/api/system/extend", { method: "POST", body: JSON.stringify({}) });
      if (data.ok) {
        state.timer = data.self_destruct;
        state.lastTick = Date.now();
        renderTimer();
        toast("Session extended", "ok");
      }
    } catch (err) {
      toast(err.message, "error");
    }
  });

  setInterval(renderTimer, 1000);

  /* ---------- events (SSE with polling fallback) ---------- */
  const applyPayload = (payload) => {
    if (payload.jobs) {
      state.jobs = payload.jobs;
      renderJobs();
    }
    if (payload.self_destruct) {
      state.timer = payload.self_destruct;
      state.lastTick = Date.now();
      renderTimer();
    }
  };

  let sse = null;
  const startEvents = () => {
    try {
      sse = new EventSource("/api/events");
      sse.onmessage = (event) => {
        try {
          applyPayload(JSON.parse(event.data));
        } catch {
          /* ignore */
        }
      };
      sse.onerror = () => {
        sse.close();
        sse = null;
        setTimeout(startEvents, 4000);
      };
    } catch {
      setInterval(refreshJobs, 2000);
    }
  };

  /* ---------- boot ---------- */
  const boot = async () => {
    populateQuality();
    try {
      state.config = await api("/api/config");
      $("#versionLabel").textContent = `v${state.config.version}`;
      $("#folderInput").value = state.config.download_dir || "";
      if (state.config.self_destruct_seconds > 0) {
        state.timer = {
          enabled: true,
          remaining_seconds: state.config.self_destruct_seconds,
          extendable: state.config.extendable,
          expired: false,
        };
        state.lastTick = Date.now();
        renderTimer();
      }
    } catch {
      /* ignore */
    }

    try {
      const ff = await api("/api/system/ffmpeg");
      const badge = $("#ffmpegBadge");
      badge.textContent = ff.available ? `ffmpeg: ${ff.version.split(",")[0]}` : "ffmpeg: not found";
      badge.classList.toggle("ok", ff.available);
      badge.classList.toggle("bad", !ff.available);
    } catch {
      /* ignore */
    }

    refreshJobs();
    renderHistory();
    startEvents();
  };

  boot();
})();
