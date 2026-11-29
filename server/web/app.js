// Dost app: one set of screens for the Android app and the web (decision 37),
// built from the approved design (decision 39). Server contract: README.
import { startDost } from "./dost-voice.js";

const LANGS = [
  { code: "kn-IN", key: "kn", native: "ಕನ್ನಡ", en: "Kannada" },
  { code: "hi-IN", key: "hi", native: "हिंदी", en: "Hindi" },
  { code: "ta-IN", key: "en", native: "தமிழ்", en: "Tamil" },
  { code: "te-IN", key: "en", native: "తెలుగు", en: "Telugu" },
  { code: "en-IN", key: "en", native: "English", en: "English" },
  { code: "mr-IN", key: "en", native: "मराठी", en: "Marathi" },
];
const ICONS = {
  mic: '<path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2M12 19v3"/>',
  moon: '<path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/>',
  speaker: '<path d="M11 5 6 9H2v6h4l5 4z"/><path d="M15.5 8.5a5 5 0 0 1 0 7M19 5a10 10 0 0 1 0 14"/>',
  eyeoff: '<path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z"/><path d="M3 3l18 18"/>',
  user: '<circle cx="12" cy="7" r="4"/><path d="M5 21v-1a7 7 0 0 1 14 0v1"/>',
  school: '<path d="M2 8l10-5 10 5-10 5z"/><path d="M6 10v5c0 1.7 2.7 3 6 3s6-1.3 6-3v-5"/>',
  pill: '<path d="M10.5 20.5 3.5 13.5a5 5 0 0 1 7-7l7 7a5 5 0 0 1-7 7z"/><path d="m8.5 8.5 7 7"/>',
  phone: '<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.5 2.1L8 9.9a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.7 2z"/>',
  hangup: '<path d="M3 15.5c5-4.7 13-4.7 18 0l-2.3 2.3-3.2-1.6v-2.3a10 10 0 0 0-7 0v2.3l-3.2 1.6z"/>',
  contacts: '<path d="M16 21v-2a4 4 0 0 0-8 0v2M12 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8z"/>',
  bell: '<path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9M10.3 21a1.9 1.9 0 0 0 3.4 0"/>',
  check: '<path d="M5 12l5 5L20 7"/>', plus: '<path d="M12 5v14M5 12h14"/>', back: '<path d="m15 18-6-6 6-6"/>',
  chevron: '<path d="m9 18 6-6-6-6"/>', clock: '<path d="M12 8v4l3 2M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18z"/>',
  gear: '<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z"/>',
  alert: '<path d="M12 8v5M12 16h.01M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/>',
};
const icon = (n) => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICONS[n] || ""}</svg>`;
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

// ---- state (per-device conveniences only; real data lives on the server) ----
const store = {
  get(k, d) { try { const v = localStorage.getItem("dost." + k); return v === null ? d : JSON.parse(v); } catch { return d; } },
  set(k, v) { try { localStorage.setItem("dost." + k, JSON.stringify(v)); } catch {} },
  del(k) { try { localStorage.removeItem("dost." + k); } catch {} },
};
let STR = {}, lang = store.get("lang", null), token = store.get("token", null), me = null;
let draft = store.get("draft", { family: [] });
const app = document.getElementById("app");
// Where the Dost server is. Empty on the web (same address); the Android app sets it in config.js.
const BASE = (window.DOST_SERVER || "").replace(/\/$/, "");

function t(key, vars = {}) {
  const k = (LANGS.find((l) => l.code === lang) || {}).key || "en";
  let s = (STR[k] && STR[k][key]) ?? STR.en[key] ?? key;
  for (const [a, b] of Object.entries(vars)) s = s.replace(`{${a}}`, b);
  return s;
}
async function api(path, opts = {}) {
  const headers = { "Content-Type": "application/json", ...(token ? { Authorization: "Bearer " + token } : {}), ...(opts.headers || {}) };
  const r = await fetch(BASE + path, { ...opts, headers });
  const body = await r.json().catch(() => ({}));
  if (r.status === 401 && token) { signOut(); throw new Error(body.detail || "signed out"); }
  if (!r.ok) throw new Error(body.detail || body.error || r.statusText);
  return body;
}
const go = (route) => { location.hash = route; };
const native = () => window.Capacitor && window.Capacitor.isNativePlatform && window.Capacitor.isNativePlatform();
const plugin = (name) => window.Capacitor && window.Capacitor.Plugins && window.Capacitor.Plugins[name];

// ---- phone features (Capacitor plugins when installed; safe fallbacks on the web) ----
async function placeCall(phone) {
  const cn = window.plugins && window.plugins.CallNumber;
  if (cn) return new Promise((ok, no) => cn.callNumber(ok, no, phone, true)); // dials directly (CALL_PHONE)
  location.href = "tel:" + phone.replace(/\s/g, ""); // web: opens the dialer
}
async function pickContact() {
  const C = plugin("Contacts");
  if (!C) return null;
  await C.requestPermissions();
  const r = await C.pickContact({ projection: { name: true, phones: true } });
  const c = r && r.contact;
  return c ? { name: (c.name && (c.name.display || c.name.given)) || "", phone: (c.phones && c.phones[0] && c.phones[0].number) || "" } : null;
}
async function askPermission(kind) {
  try {
    if (kind === "mic") { const s = await navigator.mediaDevices.getUserMedia({ audio: true }); s.getTracks().forEach((x) => x.stop()); return true; }
    if (kind === "contacts" && plugin("Contacts")) return (await plugin("Contacts").requestPermissions()).contacts === "granted";
    if (kind === "notify" && plugin("LocalNotifications")) return (await plugin("LocalNotifications").requestPermissions()).display === "granted";
    if (kind === "calls") return true; // Android asks the first time a call is placed
  } catch { return false; }
  return !native(); // on the web these don't apply
}

// ---- recording 15 s for voice learning (WAV, mono) ----
async function recordWav(seconds, onTick) {
  const stream = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true } });
  const ctx = new AudioContext();
  const src = ctx.createMediaStreamSource(stream);
  const proc = ctx.createScriptProcessor(4096, 1, 1);
  const chunks = [];
  proc.onaudioprocess = (e) => chunks.push(new Float32Array(e.inputBuffer.getChannelData(0)));
  src.connect(proc); proc.connect(ctx.destination);
  for (let s = seconds; s > 0; s--) { onTick(s); await new Promise((r) => setTimeout(r, 1000)); }
  proc.disconnect(); src.disconnect(); stream.getTracks().forEach((x) => x.stop());
  const rate = ctx.sampleRate; await ctx.close();
  const n = chunks.reduce((a, c) => a + c.length, 0), pcm = new Int16Array(n);
  let o = 0; for (const c of chunks) for (const v of c) pcm[o++] = Math.max(-1, Math.min(1, v)) * 0x7fff;
  const buf = new ArrayBuffer(44 + pcm.length * 2), dv = new DataView(buf);
  const w = (p, s) => [...s].forEach((ch, i) => dv.setUint8(p + i, ch.charCodeAt(0)));
  w(0, "RIFF"); dv.setUint32(4, 36 + pcm.length * 2, true); w(8, "WAVE"); w(12, "fmt "); dv.setUint32(16, 16, true);
  dv.setUint16(20, 1, true); dv.setUint16(22, 1, true); dv.setUint32(24, rate, true); dv.setUint32(28, rate * 2, true);
  dv.setUint16(32, 2, true); dv.setUint16(34, 16, true); w(36, "data"); dv.setUint32(40, pcm.length * 2, true);
  new Int16Array(buf, 44).set(pcm);
  return new Blob([buf], { type: "audio/wav" });
}

// ---- conversation ----
// One voice conversation at a time. A new one starts only after the old one has
// fully closed (so the mic is free). A home conversation is kept alive: if the
// link drops, it reconnects, waiting longer each time.
const conversation = {
  live: null, closing: Promise.resolve(), wanted: null, retryIn: 2000,

  async start(opts) {
    this.wanted = opts;
    await this.close();
    if (this.wanted !== opts) return; // replaced by a newer start while closing
    try {
      this.live = await startDost({
        user: opts.user, token, setup: opts.setup, server: BASE ? new URL(BASE) : undefined,
        onUser: opts.onUser, onDost: opts.onDost, onSpoken: opts.onSpoken,
        onState: (state) => { opts.onState(state); if (state === "ready") this.retryIn = 2000; if (state === "ended" || state === "error") this.dropped(opts); },
        onMessage: (m) => this.message(m, opts),
      });
    } catch { opts.onState("error"); this.dropped(opts); }
  },

  // The server ended it on purpose (e.g. replaced by another device): don't reconnect.
  message(m, opts) {
    if (m.type === "end") { this.wanted = null; this.close(); opts.onState(m.reason); return; }
    if (m.type === "reminder_due") showReminder(m);
    if (m.type === "reminder_closed") hideOverlay();
    if (m.type === "call") showCall(m);
    if (opts.onMessage) opts.onMessage(m);
  },

  dropped(opts) {
    if (!opts.keepAlive || this.wanted !== opts) return;
    this.live = null;
    setTimeout(() => this.wanted === opts && this.start(opts), this.retryIn);
    this.retryIn = Math.min(this.retryIn * 2, 30000);
  },

  close() {
    if (this.live) { const l = this.live; this.live = null; this.closing = Promise.resolve(l.stop()).catch(() => {}); }
    return this.closing;
  },

  stop() { this.wanted = null; return this.close(); },
};

// ---- overlays: Dost speaks first, calling ----
let overlay = null;
function hideOverlay() { if (overlay) { overlay.remove(); overlay = null; } }
function showReminder(m) {
  hideOverlay();
  overlay = document.createElement("section");
  overlay.className = "fullscreen"; overlay.setAttribute("role", "alertdialog"); overlay.setAttribute("aria-live", "assertive");
  overlay.innerHTML = `<span class="small" style="color: var(--aqua)">${esc(m.time || "")} · ${t("dostSpeaking")}</span>
    <div class="orb">${icon("pill")}</div><h1 class="center" style="font-size: 34px">${esc(m.what)}</h1>
    <p class="center" style="font-size: 20px">${t("reminderAnswers")}</p>`;
  document.body.append(overlay);
  setTimeout(hideOverlay, 5 * 60 * 1000);
}
function showCall(m) {
  hideOverlay();
  overlay = document.createElement("section");
  overlay.className = "fullscreen"; overlay.style.background = "var(--bg)"; overlay.style.color = "var(--ink)";
  overlay.innerHTML = `<div class="orb"><span style="font-size: 52px; font-weight: 700">${esc((m.name || "?")[0])}</span></div>
    <h1 class="center">${esc(m.name)}</h1><p class="center muted">${t("calling")}</p>
    <button class="btn danger" data-act="hangup" style="margin-top: auto">${icon("hangup")}${t("endCall")}</button>`;
  document.body.append(overlay);
  overlay.querySelector("[data-act=hangup]").onclick = hideOverlay;
  conversation.stop(); // free the mic for the phone call
  placeCall(m.phone).catch(() => {}).finally(() => setTimeout(hideOverlay, 4000));
}

// ---- screens ----
const screens = {
  voicesetup() {
    document.body.classList.add("dark");
    return `<main aria-live="polite"><div class="orb listening">${icon("mic")}</div><div class="chat" id="chat"></div>
      <p class="center muted" id="setupstate">${t("connecting")}</p>
      <a class="center" href="#signin" style="color: var(--aqua); font-weight: 600; margin-top: auto">${t("haveAccount")}</a></main>`;
  },
  about() {
    return `<main>${steps(1)}<h1>${t("aboutTitle")}</h1>
      <label class="field">${t("theirName")}<input id="f-name" value="${esc(draft.name || "")}" autocomplete="name"></label>
      <label class="field">${t("dostName")}<input id="f-dost" value="${esc(draft.dost_name || "Dost")}"><span class="hint">${t("dostNameHint")}</span></label>
      <label class="field">${t("username")}<input id="f-user" value="${esc(draft.username || "")}" autocapitalize="off" autocomplete="username"></label>
      <label class="field">${t("password")}<input id="f-pass" type="password" autocomplete="new-password"></label>
      <p class="hint" id="err" role="alert"></p>
      <button class="btn" data-act="about-next" style="margin-top: auto">${t("next")}</button></main>`;
  },
  family() {
    return `<main>${steps(2)}<h1>${t("familyTitle")}</h1><p class="muted">${t("familySub")}</p>
      <ul class="list">${(draft.family || []).map((f, i) => `<li><span class="avatar">${esc(f.name[0] || "?")}</span><span class="grow"><b>${esc(f.name)}</b><br><span class="small muted">${esc(f.relation)} · ${esc(f.phone)}</span></span><button class="iconbtn" data-del="${i}" aria-label="Remove ${esc(f.name)}">×</button></li>`).join("") || `<li class="muted">—</li>`}</ul>
      <div class="card"><label class="field">${t("relation")}<input id="m-rel" placeholder="maga / son"></label>
        <label class="field">${t("personName")}<input id="m-name"></label>
        <label class="field">${t("phone")}<input id="m-phone" type="tel" inputmode="tel"></label>
        <p class="hint" id="err" role="alert"></p>
        <button class="btn ghost" data-act="fam-add">${icon("plus")}${t("add")}</button>
        ${plugin("Contacts") ? `<button class="btn ghost" data-act="fam-contacts">${icon("contacts")}${t("fromContacts")}</button>` : ""}</div>
      <button class="btn" data-go="perms">${t("next")}</button></main>`;
  },
  perms() {
    const row = (k, ic, a, b) => `<div class="card row" style="flex-direction: row"><span class="icon">${icon(ic)}</span><span class="grow"><b>${t(a)}</b><br><span class="small muted">${t(b)}</span></span>
      <button class="btn" style="width: auto; min-height: 44px" data-perm="${k}">${t("allow")}</button></div>`;
    return `<main>${steps(3)}<h1>${t("permsTitle")}</h1><p class="muted">${t("permsSub")}</p>
      ${row("mic", "mic", "permMic", "permMicWhy")}${row("contacts", "contacts", "permContacts", "permContactsWhy")}
      ${row("calls", "phone", "permCalls", "permCallsWhy")}${row("notify", "bell", "permNotify", "permNotifyWhy")}
      <button class="btn" data-act="create" style="margin-top: auto">${t("next")}</button><p class="hint" id="err" role="alert"></p></main>`;
  },
  voice() {
    return `<main>${steps(4)}<h1>${t("voiceTitle")}</h1><p class="muted">${t("voiceSub")}</p>
      <div class="orb" id="vorb">${icon("mic")}</div><p class="center" id="vstate" aria-live="polite"></p>
      <button class="btn" data-act="record">${t("startRecording")}</button>
      <button class="btn ghost" data-go="home">${t("skipVoice")}</button></main>`;
  },
  signin() {
    return `<main><div class="orb">${icon("mic")}</div><h1 class="center">Dost</h1>
      <div class="card"><label class="field">${t("username")}<input id="s-user" autocapitalize="off" autocomplete="username"></label>
      <label class="field">${t("password")}<input id="s-pass" type="password" autocomplete="current-password"></label>
      <p class="hint" id="err" role="alert"></p><button class="btn" data-act="signin">${t("signIn")}</button></div>
      <button class="btn ghost" data-go="voicesetup">${t("setUpNew")}</button><p class="center small muted">${t("guardianHint")}</p></main>`;
  },
  home() {
    const p = me && me.people && me.people[0];
    if (!p) return screens.signin();
    const blind = p.kind === "blind";
    document.body.classList.toggle("dark", blind);
    const nx = p.next;
    return `<main>
      <div class="top"><span class="small muted">${new Date().toLocaleDateString(lang || "en-IN", { weekday: "long", day: "numeric", month: "long" })}</span>
        <a class="iconbtn" href="#settings/${esc(p.id)}" aria-label="${t("settings")}">${icon("gear")}</a></div>
      <div class="orb" id="orb">${icon("moon")}</div>
      <h1 class="center" style="font-size: ${blind ? 40 : 30}px">${t("say", { name: esc(p.dost_name) })}</h1>
      <p class="center muted" id="hstate" aria-live="polite">${t("connecting")}</p>
      <div class="card"><span class="eyebrow">${t("next_")}</span>
        ${nx ? `<div class="row"><span class="icon">${icon("pill")}</span><span class="grow"><b style="font-size: 22px">${esc(nx.what)}</b><br><span class="muted">${fmt(nx.due)}${nx.repeat === "daily" ? " · " + t("daily") : ""}</span></span></div>` : `<p class="muted">${t("nothingNext")}</p>`}</div>
      <div class="stats"><div class="stat"><b>${p.done_today}</b><span class="small muted">${t("doneToday")}</span></div>
        <div class="stat"><b>${esc(p.last_talked || "—")}</b><span class="small muted">${t("lastTalked")}</span></div></div>
    </main>`;
  },
  people() {
    const ppl = (me && me.people) || [];
    return `<main class="wide"><div class="top"><h1>${t("peopleTitle")}</h1>
        <div class="row"><a class="iconbtn" href="#voicesetup" aria-label="${t("setUpNew")}">${icon("plus")}</a><button class="iconbtn" data-act="signout" aria-label="${t("signOut")}">${icon("back")}</button></div></div>
      ${ppl.filter((p) => p.no_answer).map((p) => `<div class="banner">${icon("clock")}<span><b>${esc(p.name)}</b>: ${p.no_answer} ${t("noAnswer")}</span></div>`).join("")}
      <div class="cards">${ppl.map((p) => `<a class="card" href="#person/${esc(p.id)}" style="text-decoration: none; color: inherit">
        <div class="row"><span class="avatar">${esc(p.name[0])}</span><span class="grow"><b style="font-size: 18px">${esc(p.name)}</b><br><span class="small muted">${t("kind_" + p.kind)} · ${esc(langName(p.language))} · "${esc(p.dost_name)}"</span></span>${icon("chevron")}</div>
        <div class="grid2" style="grid-template-columns: repeat(3, minmax(0, 1fr))">
          <div class="stat"><b>${p.done_today}</b><span class="small muted">${t("doneToday")}</span></div>
          <div class="stat"><b>${p.no_answer}</b><span class="small muted">${t("noAnswer")}</span></div>
          <div class="stat"><b>${esc(p.last_talked || "—")}</b><span class="small muted">${t("lastTalked")}</span></div></div></a>`).join("")}</div></main>`;
  },
  async person(pid, tab = "today") {
    const p = ((me && me.people) || []).find((x) => x.id === pid);
    if (!p) return screens.people();
    const r = await api(`/api/people/${encodeURIComponent(pid)}/reminders`);
    const tabs = ["today", "reminders", "family", "settings"].map((k) => `<button role="tab" aria-selected="${k === tab}" data-tab="${k}">${t(k)}</button>`).join("");
    let body = "";
    if (tab === "today") {
      const today = new Date().toISOString().slice(0, 10);
      const rows = [...r.history.filter((h) => h.done_at.slice(0, 10) === today).map((h) => ({ time: fmt(h.done_at, true), what: h.what, pill: `<span class="pill done">${t("allowed")}</span>` })),
        ...r.upcoming.map((u) => ({ time: fmt(u.due, true), what: u.what, pill: `<span class="pill">${u.status === "no answer" ? t("noAnswer") : u.repeat === "daily" ? t("daily") : t("once")}</span>` }))];
      body = `<ul class="list">${rows.map((x) => `<li><b style="width: 64px" class="small">${esc(x.time)}</b><span class="grow">${esc(x.what)}</span>${x.pill}</li>`).join("") || `<li class="muted">—</li>`}</ul>`;
    } else if (tab === "reminders") {
      body = `<div class="card"><h2>${t("addReminder")}</h2>
        <label class="field">${t("what")}<input id="r-what" placeholder="BP maatre"></label>
        <div class="grid2"><label class="field">${t("day")}<select id="r-day"><option value="tomorrow">${t("tomorrow")}</option><option value="today">${t("todayWord")}</option></select></label>
        <label class="field">${t("time")}<input id="r-time" type="time" value="08:30"></label></div>
        <label class="field">${t("repeat")}<select id="r-repeat"><option value="daily">${t("daily")}</option><option value="once">${t("once")}</option></select></label>
        <p class="hint" id="err" role="alert"></p><button class="btn" data-act="add-reminder" data-pid="${esc(pid)}">${icon("plus")}${t("add")}</button></div>
        <ul class="list">${r.upcoming.map((u) => `<li><b class="small" style="width: 110px">${esc(fmt(u.due))}</b><span class="grow">${esc(u.what)}</span></li>`).join("")}</ul>`;
    } else if (tab === "family") {
      body = `<ul class="list">${p.family.map((f) => `<li><span class="avatar">${esc(f.name[0])}</span><span class="grow"><b>${esc(f.name)}</b><br><span class="small muted">${esc(f.relation)} · ${esc(f.phone)}</span></span></li>`).join("") || `<li class="muted">—</li>`}</ul>`;
    } else {
      body = settingsForm(p);
    }
    return `<main class="wide"><div class="row"><a class="iconbtn" href="#people" aria-label="${t("back")}">${icon("back")}</a><span class="grow"><h1>${esc(p.name)}</h1><span class="small muted">${esc(langName(p.language))} · "${esc(p.dost_name)}"</span></span></div>
      <div class="tabs" role="tablist" data-pid="${esc(pid)}">${tabs}</div>${body}</main>`;
  },
  settings(pid) {
    const p = ((me && me.people) || []).find((x) => x.id === pid);
    return p ? `<main><div class="row"><a class="iconbtn" href="#home" aria-label="${t("back")}">${icon("back")}</a><h1>${t("settings")}</h1></div>${settingsForm(p)}
      <button class="btn ghost" data-act="signout">${t("signOut")}</button></main>` : screens.signin();
  },
};
function settingsForm(p) {
  return `<div class="card"><label class="field">${t("language")}<select id="st-lang">${LANGS.map((l) => `<option value="${l.code}" ${l.code === p.language ? "selected" : ""}>${l.native} · ${l.en}</option>`).join("")}</select></label>
    <label class="field">${t("dostName")}<input id="st-dost" value="${esc(p.dost_name)}"></label>
    <p class="hint" id="err" role="alert"></p><button class="btn" data-act="save-settings" data-pid="${esc(p.id)}">${t("save")}</button>
    <button class="btn ghost" data-act="relearn" data-pid="${esc(p.id)}">${icon("mic")}${t("voiceTitle")}</button>
    <button class="btn danger" data-act="delete" data-pid="${esc(p.id)}" data-name="${esc(p.name)}">${t("deleteData")}</button></div>`;
}
const steps = (n) => `<div><div class="steps">${[1, 2, 3, 4].map((i) => `<div class="${i <= n ? "on" : ""}"></div>`).join("")}</div><p class="eyebrow" style="margin-top: 8px">${t("step", { n })}</p></div>`;
const langName = (c) => (LANGS.find((l) => l.code === c) || { en: c }).en;
function fmt(iso, timeOnly = false) {
  const d = new Date(iso);
  return timeOnly ? d.toLocaleTimeString(lang || "en-IN", { hour: "numeric", minute: "2-digit" })
    : d.toLocaleString(lang || "en-IN", { weekday: "short", hour: "numeric", minute: "2-digit" });
}
function err(msg) { const e = document.getElementById("err"); if (e) e.textContent = msg; }
function signOut() { conversation.stop(); api("/api/logout", { method: "POST" }).catch(() => {}); token = null; me = null; store.del("token"); go("signin"); }
async function loadMe() { me = token ? await api("/api/me") : null; scheduleNotifications().catch(() => {}); return me; }

// Reminders as phone notifications, so they arrive even when the app isn't on screen.
async function scheduleNotifications() {
  const LN = plugin("LocalNotifications");
  if (!LN || !me || me.role !== "person" || !me.people[0]) return;
  const pid = me.people[0].id;
  const r = await api(`/api/people/${encodeURIComponent(pid)}/reminders`);
  const pending = await LN.getPending();
  if (pending.notifications.length) await LN.cancel({ notifications: pending.notifications.map((n) => ({ id: n.id })) });
  const now = Date.now();
  const list = r.upcoming.filter((u) => new Date(u.due).getTime() > now).slice(0, 50).map((u) => ({
    id: Number(u.id), title: me.people[0].dost_name, body: u.what,
    schedule: u.repeat === "daily" ? { on: { hour: new Date(u.due).getHours(), minute: new Date(u.due).getMinutes() }, allowWhileIdle: true } : { at: new Date(u.due), allowWhileIdle: true },
  }));
  if (list.length) await LN.schedule({ notifications: list });
}
function saveDraft() { store.set("draft", draft); }

// ---- router ----
async function render() {
  const [route, arg, arg2] = (location.hash.slice(1) || "").split("/");
  document.body.classList.remove("dark");
  if (route !== "home" && route !== "voicesetup") conversation.stop();
  if (!navigator.onLine) { app.innerHTML = `<main><div class="banner attention">${icon("alert")}${t("offline")}</div></main>`; return; }
  try {
    if (!route) { if (token && (await loadMe())) return go(me.role === "guardian" ? "people" : "home"); return go("voicesetup"); }
    if (["home", "people", "person", "settings"].includes(route) && !me) { if (!token) return go("signin"); await loadMe(); }
    if (route === "home" || route === "voicesetup") health = await api("/api/dost/state");
    const html = await (screens[route] || screens.voicesetup)(arg, arg2);
    app.innerHTML = html;
    app.querySelector("h1")?.focus?.();
    after(route);
  } catch (e) { app.innerHTML = `<main><div class="banner attention">${icon("alert")}${esc(t("error", { msg: e.message }))}</div><button class="btn" onclick="location.reload()">↻</button></main>`; }
}
let health = { missing_keys: [] };
function after(route) {
  if (route === "home") {
    const p = me.people[0], orb = document.getElementById("orb"), st = document.getElementById("hstate");
    const words = { connecting: t("connecting"), ready: t("waiting"), ended: t("serverDown"), error: t("serverDown"), replaced: t("replaced") };
    // Without the server's keys Dost can't hear or speak: say so instead of connecting.
    if (health.missing_keys.length) { st.textContent = t("keyNotSet"); return; }
    conversation.start({ user: p.id, keepAlive: true,
      onState: (s) => { st.textContent = words[s] || s; },
      onUser: () => { orb.classList.add("listening"); orb.innerHTML = icon("mic"); st.textContent = t("listening"); } });
  }
  if (route === "voicesetup") {
    const chat = document.getElementById("chat"), st = document.getElementById("setupstate");
    const add = (who, text) => { chat.insertAdjacentHTML("beforeend", `<div class="bubble ${who === "Dost" ? "dost" : "you"}"><span>${esc(who.toUpperCase())}</span>${esc(text)}</div>`); chat.lastElementChild.scrollIntoView(); };
    if (health.missing_keys.length) { st.textContent = t("keyNotSet"); return; }
    // Where to go once Dost has finished saying its line about the step.
    let next = null;
    conversation.start({ setup: true,
      onUser: (x) => add("You", x), onDost: (x) => add("Dost", x),
      onSpoken: () => { if (next) { const r = next; next = null; go(r); } },
      onState: (s) => { st.textContent = { connecting: t("connecting"), ended: t("serverDown"), error: t("serverDown") }[s] || ""; },
      onMessage: (m) => {
        if (m.type !== "setup") return;
        if (m.step === "language") { lang = m.value; store.set("lang", lang); }
        if (m.step === "kind") { draft.kind = m.value; saveDraft(); }
        if (m.step === "mode" && m.value === "screen") { draft.language = lang; saveDraft(); next = "about"; }
        if (m.step === "done") {
          token = m.token; store.set("token", token); store.del("draft");
          if (m.voice_learnt) next = "home";
          else st.innerHTML = `${esc(t("learningVoice"))}<br><a href="#home" style="color: var(--aqua)">${t("next")}</a>`;
        }
        if (m.step === "voice") next = "home";
      } });
  }
}

// ---- actions ----
app.addEventListener("click", async (e) => {
  const b = e.target.closest("button, [data-go]");
  if (!b) return;
  const d = b.dataset;
  try {
    if (d.go) return go(d.go);
    if (d.del !== undefined) { draft.family.splice(+d.del, 1); saveDraft(); return render(); }
    if (d.tab) return go(`person/${b.parentElement.dataset.pid}/${d.tab}`);
    if (d.perm) { const ok = await askPermission(d.perm); b.textContent = ok ? t("allowed") : "✕"; b.disabled = ok; return; }
    const a = d.act;
    if (a === "about-next") {
      const v = (id) => document.getElementById(id).value.trim();
      if (!v("f-name") || !v("f-dost") || !v("f-user") || v("f-pass").length < 8) return err(t("password"));
      Object.assign(draft, { name: v("f-name"), dost_name: v("f-dost"), username: v("f-user"), password: v("f-pass"), language: draft.language || lang });
      saveDraft(); return go("family");
    }
    if (a === "fam-add") {
      const v = (id) => document.getElementById(id).value.trim();
      if (!v("m-rel") || !v("m-name") || !/^\+?[0-9 ]{6,16}$/.test(v("m-phone"))) return err(t("phone"));
      draft.family.push({ relation: v("m-rel"), name: v("m-name"), phone: v("m-phone") }); saveDraft(); return render();
    }
    if (a === "fam-contacts") { const c = await pickContact(); if (c) { document.getElementById("m-name").value = c.name; document.getElementById("m-phone").value = c.phone.replace(/[^0-9+ ]/g, ""); } return; }
    if (a === "create") {
      const r = await api("/api/setup", { method: "POST", body: JSON.stringify({ kind: draft.kind, language: draft.language || lang, name: draft.name, dost_name: draft.dost_name, family: draft.family, username: draft.username, password: draft.password }) });
      token = r.token; store.set("token", token); delete draft.password; store.del("draft"); await loadMe(); return go("voice");
    }
    if (a === "record" || a === "relearn") {
      if (a === "relearn") return go("voice");
      const vs = document.getElementById("vstate"), orb = document.getElementById("vorb"); orb.classList.add("listening"); b.disabled = true;
      const wav = await recordWav(15, (s) => { vs.textContent = t("recording", { s }); });
      const pid = me.people[0].id;
      const r = await fetch(BASE + `/api/voice/enrol?user=${encodeURIComponent(pid)}`, { method: "POST", headers: { "Content-Type": "audio/wav", Authorization: "Bearer " + token }, body: wav });
      const j = await r.json().catch(() => ({}));
      orb.classList.remove("listening"); b.disabled = false;
      if (!r.ok) { vs.textContent = j.error || j.detail || r.statusText; return; }
      vs.textContent = t("voiceDone");
      b.textContent = t("finish"); b.dataset.act = ""; b.dataset.go = "home"; return;
    }
    if (a === "signin") {
      const r = await api("/api/login", { method: "POST", body: JSON.stringify({ username: document.getElementById("s-user").value, password: document.getElementById("s-pass").value }) });
      token = r.token; store.set("token", token); await loadMe();
      if (!lang && me.people[0]) { lang = me.people[0].language; store.set("lang", lang); }
      return go(me.role === "guardian" ? "people" : "home");
    }
    if (a === "signout") return signOut();
    if (a === "add-reminder") {
      const v = (id) => document.getElementById(id).value.trim();
      if (!v("r-what")) return err(t("what"));
      await api(`/api/people/${encodeURIComponent(d.pid)}/reminders`, { method: "POST", body: JSON.stringify({ what: v("r-what"), day: v("r-day"), time: v("r-time"), repeat: v("r-repeat") }) });
      await loadMe(); return render();
    }
    if (a === "save-settings") {
      await api(`/api/people/${encodeURIComponent(d.pid)}`, { method: "PATCH", body: JSON.stringify({ language: document.getElementById("st-lang").value, dost_name: document.getElementById("st-dost").value.trim() }) });
      await loadMe(); return err(t("saved"));
    }
    if (a === "delete") {
      if (!confirm(t("deleteConfirm", { name: d.name }))) return;
      await api(`/api/people/${encodeURIComponent(d.pid)}`, { method: "DELETE" });
      await loadMe(); return go(me.role === "guardian" ? "people" : "signin");
    }
  } catch (x) { err(x.message); }
});

window.addEventListener("hashchange", render);
window.addEventListener("online", render);
window.addEventListener("offline", render);
fetch("./strings.json").then((r) => r.json()).then((s) => { STR = s; render(); });
