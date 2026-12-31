"use strict";
const BRAIN_FILES = ["lane.md", "style.md", "hooks.md", "sources.md", "feedback_log.md"];
const $ = (sel) => document.querySelector(sel);
const state = { channel: "all", selected: null, data: null, rendered: "", allPosted: false };

// All text goes in through textContent, never innerHTML.
function el(tag, props = {}, ...children) {
  const node = document.createElement(tag);
  Object.assign(node, props);
  node.append(...children.flat().filter((c) => c !== null && c !== undefined && c !== false));
  return node;
}

function toast(message, bad = false) {
  const t = $("#toast");
  t.textContent = message;
  t.className = "show" + (bad ? " bad" : "");
  clearTimeout(t.timer);
  t.timer = setTimeout(() => (t.className = ""), 4000);
}

async function api(path, method = "GET", body) {
  const res = await fetch(path, { method, headers: { "Content-Type": "application/json", "X-Autopilot": "1" },
    body: body ? JSON.stringify(body) : undefined });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(typeof data.detail === "string" ? data.detail : res.statusText);
  return data;
}

async function act(fn, done) {
  try { await fn(); if (done) toast(done); } catch (e) { toast(e.message, true); }
  state.rendered = "";
  await refresh();
}

const sameDay = (iso) => new Date(iso).toDateString() === new Date().toDateString();
const COLUMNS = [
  ["Needs you", (v) => v.status === "needs_you"],
  ["Doing now", (v) => ["scripted", "needs_script", "producing", "qa_failed", "failed"].includes(v.status)],
  ["Scheduled", (v) => v.status === "scheduled"],
  ["Posted today", (v) => v.status === "posted" && (state.allPosted || sameDay(v.posted_at))],
];

function visible() {
  return state.data.videos.filter((v) => state.channel === "all" || v.channel === state.channel);
}
function ordered() {
  return COLUMNS.flatMap(([, match]) => visible().filter(match));
}

function checklist(video) {
  return el("ul", { className: "checks" }, video.qa.map((c) =>
    el("li", { className: c.status }, el("b", { textContent: { pass: "✓", fail: "✗", warn: "!" }[c.status] }),
      el("div", {}, c.name + " ", el("span", { textContent: c.detail })))));
}

function shotSheet(video) {
  const used = Object.fromEntries((video.render?.shots || []).map((s) => [s.shot, s]));
  const rows = (video.script?.shots || []).map((s, i) => {
    const u = used[i + 1];
    const label = u ? (u.fallback_reason ? `${u.requested} → ${u.used}` : u.used) : s.renderer;
    return el("tr", {}, el("td", { textContent: i + 1 }), el("td", { textContent: s.sentence }),
      el("td", {}, el("span", { className: "tag " + (u ? u.used : s.renderer), textContent: label, title: u?.fallback_reason || "" })),
      el("td", {}, s.shot || "", el("div", { className: "meta", textContent: JSON.stringify(s.params || {}) })));
  });
  return el("details", {}, el("summary", { textContent: `Shot sheet (${rows.length} shots)` }),
    el("table", {}, el("tr", {}, ["#", "Sentence", "Renderer", "Shot / params"].map((h) => el("th", { textContent: h }))), rows));
}

function button(label, onclick, className = "") {
  return el("button", { textContent: label, className, onclick: (e) => { e.stopPropagation(); onclick(); } });
}

function metricInput(video, key, label) {
  const input = el("input", { type: "number", min: 0, step: 0.1, placeholder: label, value: video[key] ?? "", title: label });
  input.className = video[key] !== null && video[key] >= state.data.good ? "good" : "";
  input.dataset.key = key;
  return input;
}

// After a decision, move to the next card waiting for one, so a second A or R
// never lands on the video that was just approved.
function advance(from) {
  const waiting = visible().filter((v) => v.status === "needs_you");
  const next = waiting.find((v) => v.id > from) || waiting.find((v) => v.id !== from);
  state.selected = next && next.id !== from ? next.id : null;
}

function approve(v) {
  return act(async () => { await api(`/api/videos/${v.id}/approve`, "POST"); advance(v.id); }, "Approved, exported and scheduled");
}

function reject(v) {
  const reason = el("textarea", { className: "short", placeholder: "Why? This goes into brain/feedback_log.md" });
  openDialog(`Reject: ${v.title}`, [reason], "Reject", async () => {
    await api(`/api/videos/${v.id}/reject`, "POST", { reason: reason.value });
    advance(v.id);
    toast("Rejected and logged");
  });
  reason.focus();
}

function openDialog(title, body, saveLabel, onSave) {
  const dialog = $("#dialog");
  const close = () => { dialog.close(); state.rendered = ""; refresh(); };
  const save = button(saveLabel, async () => {
    try { await onSave(); close(); } catch (e) { toast(e.message, true); }
  }, "go");
  dialog.replaceChildren(el("h3", { textContent: title }), ...body, el("div", { className: "row" }, save, button("Cancel", close)));
  dialog.showModal();
}

function editScript(v) {
  const area = el("textarea", { value: JSON.stringify(v.script, null, 2), spellcheck: false });
  openDialog(`script.json: ${v.title}`, [area], "Save", async () => {
    await api(`/api/videos/${v.id}/script`, "PUT", { text: area.value });
    toast("Saved. Re-render the card to review it.");
  });
}

async function editBrain(channel, name = "lane.md") {
  const { text } = await api(`/api/brain/${channel}/${name}`);
  const area = el("textarea", { value: text, spellcheck: false });
  const picker = el("div", { className: "row" }, BRAIN_FILES.map((f) =>
    button(f, () => { $("#dialog").close(); editBrain(channel, f); }, f === name ? "on" : "")));
  openDialog(`${channel} / brain`, [picker, area], "Save", async () => {
    await api(`/api/brain/${channel}/${name}`, "PUT", { text: area.value });
    toast(`${name} saved`);
  });
}

function card(video) {
  const c = el("article", { className: "card" + (video.id === state.selected ? " selected" : "") });
  c.dataset.id = video.id;
  c.onclick = () => select(video.id, false);
  c.append(el("div", { className: "meta", textContent: `#${video.id} · ${state.data.channels[video.channel]}` }),
    el("h3", { textContent: video.title }));
  if (["needs_you", "qa_failed"].includes(video.status) && video.has_video)
    c.append(el("video", { controls: true, preload: "metadata", src: `/media/${video.id}?v=${video.updated_at}` }));
  if (video.status === "scheduled")
    c.append(el("div", { className: "step", textContent: "Posts " + new Date(video.scheduled_at).toLocaleString() }));
  else if (video.status !== "posted")
    c.append(el("div", { className: "step", textContent: `${video.status.replace("_", " ")} · ${video.step}` }));
  if (video.error) c.append(el("div", { className: "error", textContent: video.error }));
  if (video.qa?.length && video.status !== "posted") {
    const open = ["needs_you", "qa_failed"].includes(video.status);
    c.append(el("details", { open }, el("summary", { textContent: "QA checklist" }), checklist(video)));
  }
  if (video.script && video.status !== "posted") c.append(shotSheet(video));

  const row = el("div", { className: "row" });
  if (video.status === "needs_you") row.append(button("Approve (A)", () => approve(video), "go"));
  if (["needs_you", "qa_failed", "failed", "needs_script", "scripted", "scheduled"].includes(video.status))
    row.append(button("Reject (R)", () => reject(video), "no"));
  if (["needs_you", "qa_failed", "failed", "needs_script", "scripted", "producing"].includes(video.status))
    row.append(button(video.status === "producing" ? "Restart stuck render" : "Re-render",
      () => act(() => api(`/api/videos/${video.id}/render`, "POST"), "Render queued")));
  if (["needs_you", "qa_failed", "failed", "needs_script", "scripted"].includes(video.status) && video.script)
    row.append(button("Edit script", () => editScript(video)));
  if (video.status === "scheduled") row.append(button("Unschedule", () =>
    act(() => api(`/api/videos/${video.id}/unschedule`, "POST"), "Back in Needs you")));
  if (video.status === "scheduled") row.append(button("Mark posted", () =>
    act(() => api(`/api/videos/${video.id}/posted`, "POST"), "Marked posted"), "go"));
  if (video.status === "posted") {
    const stayed = metricInput(video, "stayed_pct", "Viewed %");
    const apv = metricInput(video, "apv_pct", "APV %");
    const num = (i) => (i.value === "" ? null : Number(i.value));
    row.append(stayed, apv, button("Save", () =>
      act(() => api(`/api/videos/${video.id}/metrics`, "POST", { stayed_pct: num(stayed), apv_pct: num(apv) }), "Saved")));
    c.append(el("div", { className: "meta", textContent:
      `Viewed vs. swiped away: ${video.stayed_pct ?? "–"}% · APV: ${video.apv_pct ?? "–"}% · target ${state.data.good}%+` }));
  }
  c.append(row);
  return c;
}

function header() {
  const { channels } = state.data;
  $("#tabs").replaceChildren(...["all", ...Object.keys(channels)].map((key) =>
    button(key === "all" ? "All" : key, () => { state.channel = key; state.rendered = ""; draw(); },
      state.channel === key ? "on" : "")));
  const targets = state.channel === "all" ? Object.keys(channels) : [state.channel];
  $("#actions").replaceChildren(...targets.flatMap((ch) => {
    const tag = targets.length > 1 ? ` · ${ch}` : "";
    return [
      button("▶ Run Next Batch" + tag, () => act(() => api(`/api/channels/${ch}/batch`, "POST", { count: 1 }), "Batch queued")),
      button("Test Blender shot" + tag, () => act(() => api(`/api/channels/${ch}/test-shot`, "POST"), "Test shot queued")),
      button("Edit brain" + tag, () => editBrain(ch)),
    ];
  }));
}

function notice() {
  const lines = [];
  if (!state.data.blender) lines.push("Blender not found: blender shots use FFmpeg motion shots.");
  for (const job of state.data.jobs.filter((j) => state.channel === "all" || j.channel === state.channel).slice(-4)) {
    if (job.state === "queued" || job.state === "running") lines.push(`${job.kind} · ${job.channel}: ${job.state}`);
    if (job.state === "error") lines.push(`${job.kind} · ${job.channel} failed: ${job.error}`);
    if (job.kind === "test-shot" && job.state === "done")
      lines.push(el("div", {}, `Test shot (${job.channel}): ${job.result.renderer}, ${job.result.note || "ok"} `,
        el("a", { href: `/media/test/${job.channel}`, target: "_blank", textContent: "watch", style: "color:var(--yellow)" })));
  }
  $("#notice").replaceChildren(...lines.map((l) => (typeof l === "string" ? el("div", { textContent: l }) : l)));
}

function draw() {
  if (!state.data) return;
  // Only rebuild when something changed, so playing videos and typed numbers survive polling.
  const snapshot = JSON.stringify([state.data.videos, state.channel, state.allPosted]);
  notice();
  if (snapshot === state.rendered) return;
  state.rendered = snapshot;
  header();
  const ids = ordered().map((v) => v.id);
  if (state.selected !== null && !ids.includes(state.selected)) state.selected = null;
  if (state.selected === null) state.selected = visible().find((v) => v.status === "needs_you")?.id ?? null;
  $("#board").replaceChildren(...COLUMNS.map(([name, match]) => {
    const items = visible().filter(match);
    const title = el("h2", {}, name, el("span", { textContent: items.length }));
    const extra = name === "Posted today" ? button(state.allPosted ? "Show today only" : "Show older posts",
      () => { state.allPosted = !state.allPosted; draw(); }) : null;
    return el("section", {}, title, extra,
      items.length ? items.map(card) : el("div", { className: "empty", textContent: "Nothing here" }));
  }));
}

function select(id, scroll = true) {
  state.selected = id;
  document.querySelectorAll(".card").forEach((c) => c.classList.toggle("selected", Number(c.dataset.id) === id));
  if (scroll) document.querySelector(".card.selected")?.scrollIntoView({ block: "nearest", behavior: "smooth" });
}

document.addEventListener("keydown", (e) => {
  if ($("#dialog").open || e.ctrlKey || e.metaKey || e.altKey || e.repeat) return;
  if (e.target.matches("input, textarea, select")) return;
  const list = ordered();
  const at = list.findIndex((v) => v.id === state.selected);
  const current = list[at];
  const key = e.key.toLowerCase();
  if ((key === "j" || key === "k") && list.length) {
    select(list[Math.min(list.length - 1, Math.max(0, at + (key === "j" ? 1 : -1)))].id);
  } else if (key === "a" && current?.status === "needs_you") {
    approve(current);
  } else if (key === "r" && current && !["posted", "producing"].includes(current.status)) {
    reject(current);
  } else return;
  e.preventDefault();
});

async function refresh() {
  if ($("#dialog").open) return;
  try { state.data = await api("/api/board"); draw(); } catch (e) { toast("Server unreachable: " + e.message, true); }
}
refresh();
setInterval(refresh, 3000);
