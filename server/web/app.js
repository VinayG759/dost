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
  swap: '<path d="M16 3h5v5M21 3l-7 7M8 21H3v-5M3 21l7-7"/>',
  family: '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2M9 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM22 21v-2a4 4 0 0 0-3-3.9M16 3.1a4 4 0 0 1 0 7.8"/>',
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
// Two sides on one device (Tharun, 29 Nov): the person's own Dost, which the app
// always opens on, and the guardian view. Each keeps its own login, so a son
// checking on his father's phone never signs his father out.
const GUARDIAN_ROUTES = ["guardian", "gsetup", "glink", "people", "person"];
const TOKEN_KEY = { senior: "token", guardian: "gtoken" };
// Each side has its own language too: a son can read English while his father's Dost speaks Kannada.
const LANG_KEY = { senior: "lang", guardian: "glang" };
let STR = {}, lang = store.get("lang", null), mode = "senior", token = store.get("token", null), me = null;
let gdraft = store.get("gdraft", {});  // guardian setup in progress (never the passwords)
const gpass = {};  // passwords typed during guardian setup, in memory only
function useMode(m) { if (m === mode) return; mode = m; token = store.get(TOKEN_KEY[m], null); lang = store.get(LANG_KEY[m], null); me = null; }
function setLang(code) { lang = code; store.set(LANG_KEY[mode], code); }
// The languages the screens are written in (strings.json), for the guardian's choice.
function langPicker() {
  const shown = LANGS.filter((l) => STR[l.key] && (l.key !== "en" || l.code === "en-IN"));
  const cur = lang || "en-IN";
  return `<div class="chips" role="group" aria-label="${t("language")}">${shown.map((l) => `<button class="chip" data-lang="${l.code}" aria-pressed="${l.code === cur}">${l.native}</button>`).join("")}</div>`;
}
function keepToken(tk, m = mode) { store.set(TOKEN_KEY[m], tk); if (m === mode) token = tk; }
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
        onUser: opts.onUser, onDost: opts.onDost, onSpeaking: opts.onSpeaking, onSpoken: opts.onSpoken, onMicLevel: opts.onMicLevel,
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
  overlay.className = "fullscreen enter"; overlay.setAttribute("role", "alertdialog"); overlay.setAttribute("aria-live", "assertive");
  overlay.innerHTML = `<span class="small" style="color: var(--aqua)">${esc(m.time || "")} · ${t("dostSpeaking")}</span>
    <div class="orb">${icon("pill")}</div><h1 class="center" style="font-size: 34px">${esc(m.what)}</h1>
    <p class="center" style="font-size: 20px">${t("reminderAnswers")}</p>`;
  document.body.append(overlay);
  setTimeout(hideOverlay, 5 * 60 * 1000);
}
function showCall(m) {
  hideOverlay();
  overlay = document.createElement("section");
  overlay.className = "fullscreen enter"; overlay.style.background = "var(--bg)"; overlay.style.color = "var(--ink)";
  overlay.innerHTML = `<div class="orb"><span style="font-size: 52px; font-weight: 700">${esc((m.name || "?")[0])}</span></div>
    <h1 class="center">${esc(m.name)}</h1><p class="center muted">${t("calling")}</p>
    <button class="btn danger" data-act="hangup" style="margin-top: auto">${icon("hangup")}${t("endCall")}</button>`;
  document.body.append(overlay);
  const close = () => { hideOverlay(); resumeDost(); };
  overlay.querySelector("[data-act=hangup]").onclick = close;
  conversation.stop(); // free the mic for the phone call
  placeCall(m.phone).catch(() => {}).finally(() => setTimeout(close, 4000));
}
// After a call (or any time the app comes back to the front), Dost listens again.
// Never while the call is on screen: the page is hidden then, and the mic is the call's.
function resumeDost() {
  const onHome = location.hash.slice(1).split("/")[0] === "home";
  if (onHome && !document.hidden && !overlay && !conversation.wanted) render();
}
document.addEventListener("visibilitychange", resumeDost);

// ---- screens ----
const screens = {
  voicesetup() {
    return `<main class="fit" aria-live="polite"><div class="top appbar"><b class="brand">Dost</b>
        <a class="barlink" href="#signin">${t("signIn")}</a></div>
      <div class="orb small listening" id="orb">${icon("mic")}</div>
      <div class="chat" id="chat"></div>
      ${statusChip(t("connecting"))}
      <a class="switch" href="#guardian">${icon("swap")}${t("imGuardian")}</a></main>`;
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
      <p class="hint" id="err" role="alert"></p><button class="btn" data-act="signin">${t("signIn")}</button>
      <button class="btn ghost" data-go="voicesetup/signin">${icon("mic")}${t("signInByVoice")}</button></div>
      <button class="btn ghost" data-go="voicesetup">${t("setUpNew")}</button>
      <a class="switch push" href="#guardian">${icon("swap")}${t("imGuardian")}</a></main>`;
  },
  home() {
    const p = me && me.people && me.people[0];
    if (!p) return screens.signin();
    const nx = p.next;
    return `<main class="fit home">
      <div class="top appbar"><span class="small muted">${new Date().toLocaleDateString(lang || "en-IN", { weekday: "long", day: "numeric", month: "long" })}</span>
        <a class="iconbtn" href="#settings/${esc(p.id)}" aria-label="${t("settings")}">${icon("gear")}</a></div>
      <section class="hero">
        <div class="orb" id="orb">${icon("mic")}</div>
        <h1 class="center say">${t("say", { dost: esc(p.dost_name), name: esc(p.call_them || p.name) })}</h1>
        ${statusChip(t("connecting"))}
      </section>
      <div class="card next"><span class="eyebrow">${t("next_")}</span>
        <div class="row"><span class="tile">${icon(nx ? "pill" : "bell")}</span>
          <span class="grow">${nx ? `<b class="what">${esc(nx.what)}</b><br><span class="muted small">${fmt(nx.due)}${nx.repeat === "daily" ? " · " + t("daily") : ""}</span>` : `<b class="what quiet">${t("nothingNext")}</b>`}</span></div></div>
      <div class="stats"><div class="stat"><b>${p.done_today}</b><span class="small muted">${t("doneToday")}</span></div>
        <div class="stat"><b>${esc(p.last_talked || "—")}</b><span class="small muted">${t("lastTalked")}</span></div></div>
      <a class="switch push" href="#guardian">${icon("swap")}${t("imGuardian")}</a>
    </main>`;
  },
  people() {
    const ppl = (me && me.people) || [];
    return `<main class="wide"><div class="top appbar"><span class="grow"><span class="eyebrow">${t("guardianTitle")}${me.name ? " · " + esc(me.name) : ""}</span><h1>${t("peopleTitle")}</h1></span>
        <div class="row"><a class="iconbtn" href="#glink" aria-label="${t("linkPerson")}">${icon("plus")}</a></div></div>
      ${ppl.filter((p) => p.no_answer).map((p) => `<div class="banner">${icon("clock")}<span><b>${esc(p.name)}</b>: ${p.no_answer} ${t("noAnswer")}</span></div>`).join("")}
      <div class="cards">${ppl.map((p) => `<a class="card" href="#person/${esc(p.id)}" style="text-decoration: none; color: inherit">
        <div class="row"><span class="avatar">${esc(p.name[0])}</span><span class="grow"><b style="font-size: 18px">${esc(p.name)}</b><br><span class="small muted">${t("kind_" + p.kind)} · ${esc(langName(p.language))} · "${esc(p.dost_name)}"</span></span>${icon("chevron")}</div>
        <div class="grid2" style="grid-template-columns: repeat(3, minmax(0, 1fr))">
          <div class="stat"><b>${p.done_today}</b><span class="small muted">${t("doneToday")}</span></div>
          <div class="stat"><b>${p.no_answer}</b><span class="small muted">${t("noAnswer")}</span></div>
          <div class="stat"><b>${esc(p.last_talked || "—")}</b><span class="small muted">${t("lastTalked")}</span></div></div></a>`).join("")}</div>
      ${ppl.length ? "" : `<a class="btn" href="#glink">${icon("plus")}${t("linkPerson")}</a>`}
      <div class="push" style="display: flex; flex-direction: column; gap: 10px">
        <span class="eyebrow">${t("language")}</span>${langPicker()}
        <a class="switch" href="#">${icon("swap")}${t("backToDost")}</a>
        <button class="btn ghost" data-act="signout">${t("signOut")}</button></div></main>`;
  },
  async person(pid, tab = "today", day = "") {
    const p = ((me && me.people) || []).find((x) => x.id === pid);
    if (!p) return screens.people();
    const tabs = ["today", "log", "reminders", "family"].map((k) => `<button role="tab" aria-selected="${k === tab}" data-tab="${k}">${t(k)}</button>`).join("");
    let body = "";
    if (tab === "today") {
      const r = await api(`/api/people/${encodeURIComponent(pid)}/reminders`);
      const today = localDay();
      const rows = [...r.history.filter((h) => h.done_at.slice(0, 10) === today).map((h) => ({ at: h.done_at, what: h.what, pill: `<span class="pill done">${t("allowed")}</span>` })),
        ...r.upcoming.filter((u) => u.due.slice(0, 10) === today || u.status === "no answer").map((u) => ({ at: u.due, what: u.what, pill: u.status === "no answer" ? `<span class="pill no">${t("noAnswer")}</span>` : `<span class="pill">${u.repeat === "daily" ? t("daily") : t("once")}</span>` }))]
        .sort((a, b) => a.at.localeCompare(b.at));
      body = `<section class="card summary" aria-live="polite"><span class="eyebrow">${t("summaryTitle")}</span><p id="summary" class="muted">${t("summaryWriting")}</p>
          <a href="#person/${esc(pid)}/log" style="font-weight: 600">${t("readLog")} →</a></section>
        ${p.no_answer ? `<div class="banner attention">${icon("clock")}<span>${p.no_answer} ${t("noAnswer")}</span></div>` : ""}
        <span class="eyebrow">${t("remindersToday")}</span>
        <ul class="list">${rows.map((x) => `<li><b style="width: 72px" class="small">${esc(fmt(x.at, true))}</b><span class="grow">${esc(x.what)}</span>${x.pill}</li>`).join("") || `<li class="muted">—</li>`}</ul>`;
    } else if (tab === "log") {
      const c = await api(`/api/people/${encodeURIComponent(pid)}/chats${day ? "?day=" + encodeURIComponent(day) : ""}`);
      const days = c.days.includes(c.day) ? c.days : [c.day, ...c.days];
      body = `<div class="days" role="group">${days.slice(0, 14).map((d) => `<button class="chip" aria-pressed="${d === c.day}" data-day="${esc(d)}">${esc(dayName(d))}</button>`).join("")}</div>
        <div class="log">${c.entries.map((e) => logEntry(e, p)).join("") || `<p class="muted">${t("logEmpty")}</p>`}</div>`;
    } else if (tab === "reminders") {
      const r = await api(`/api/people/${encodeURIComponent(pid)}/reminders`);
      body = `<div class="card"><h2>${t("addReminder")}</h2>
        <label class="field">${t("what")}<input id="r-what" placeholder="BP maatre"></label>
        <div class="grid2"><label class="field">${t("day")}<select id="r-day"><option value="tomorrow">${t("tomorrow")}</option><option value="today">${t("todayWord")}</option></select></label>
        <label class="field">${t("time")}<input id="r-time" type="time" value="08:30"></label></div>
        <label class="field">${t("repeat")}<select id="r-repeat"><option value="daily">${t("daily")}</option><option value="once">${t("once")}</option></select></label>
        <p class="hint" id="err" role="alert"></p><button class="btn" data-act="add-reminder" data-pid="${esc(pid)}">${icon("plus")}${t("add")}</button></div>
        <ul class="list">${r.upcoming.map((u) => `<li><b class="small" style="width: 110px">${esc(fmt(u.due))}</b><span class="grow">${esc(u.what)}</span>${u.status === "no answer" ? `<span class="pill no">${t("noAnswer")}</span>` : ""}</li>`).join("") || `<li class="muted">—</li>`}</ul>`;
    } else if (tab === "family") {
      body = `<ul class="list">${p.family.map((f) => `<li><span class="avatar">${esc(f.name[0])}</span><span class="grow"><b>${esc(f.name)}</b><br><span class="small muted">${esc(f.relation)} · ${esc(f.phone)}</span></span></li>`).join("") || `<li class="muted">—</li>`}</ul>`;
    } else {
      body = settingsForm(p);
    }
    return `<main class="wide"><div class="row appbar"><a class="iconbtn" href="#people" aria-label="${t("back")}">${icon("back")}</a>
        <span class="avatar">${esc(p.name[0])}</span>
        <span class="grow"><h1 style="font-size: 22px">${esc(p.name)}</h1><span class="small muted">${t("kind_" + p.kind)} · ${esc(langName(p.language))} · "${esc(p.dost_name)}"</span></span>
        <a class="iconbtn" href="#person/${esc(pid)}/settings" aria-label="${t("settings")}">${icon("gear")}</a></div>
      ${tab === "settings" ? "" : `<div class="tabs" role="tablist" data-pid="${esc(pid)}">${tabs}</div>`}${body}</main>`;
  },
  guardian() {
    return `<main><div class="row appbar"><a class="iconbtn" href="#" aria-label="${t("backToDost")}">${icon("back")}</a><span class="eyebrow">${t("guardianTitle")}</span></div>
      <div class="orb" style="width: 140px; height: 140px">${icon("family")}</div>
      <h1 class="center">${t("guardianTitle")}</h1><p class="center muted">${t("guardianSub")}</p>
      <div style="display: flex; justify-content: center">${langPicker()}</div>
      <div class="card"><label class="field">${t("username")}<input id="s-user" autocapitalize="off" autocomplete="username"></label>
        <label class="field">${t("password")}<input id="s-pass" type="password" autocomplete="current-password"></label>
        <p class="hint" id="err" role="alert"></p><button class="btn" data-act="gsignin">${t("signIn")}</button></div>
      <button class="btn ghost" data-go="gsetup/1">${t("gFirstTime")}</button>
      <a class="switch push" href="#">${icon("swap")}${t("backToDost")}</a></main>`;
  },
  gsetup(step = "1") {
    const head = (n, title, sub) => `<div class="row appbar"><a class="iconbtn" href="#${n === 1 ? "guardian" : "gsetup/" + (n - 1)}" aria-label="${t("back")}">${icon("back")}</a>
      <div class="grow"><div class="steps">${[1, 2, 3].map((i) => `<div class="${i <= n ? "on" : ""}"></div>`).join("")}</div></div></div>
      <p class="eyebrow">${t("gStep", { n })}</p><h1>${title}</h1><p class="muted">${sub}</p>`;
    if (step === "1") return `<main>${head(1, t("gAboutTitle"), t("gAboutSub"))}
      <label class="field">${t("yourName")}<input id="g-name" value="${esc(gdraft.name || "")}" autocomplete="name"></label>
      <label class="field">${t("yourPhone")}<input id="g-phone" type="tel" inputmode="tel" value="${esc(gdraft.phone || "")}" autocomplete="tel"></label>
      ${relationPicker(gdraft.relation)}
      <p class="hint" id="err" role="alert"></p>
      <button class="btn push" data-act="g1">${t("next")}</button></main>`;
    if (step === "2") return `<main>${head(2, t("gLinkTitle"), t("gLinkSub"))}
      <div class="card"><label class="field">${t("theirUsername")}<input id="g-puser" value="${esc(gdraft.person_username || "")}" autocapitalize="off" autocomplete="off"></label>
        <label class="field">${t("theirPassword")}<input id="g-ppass" type="password" autocomplete="off"></label></div>
      ${gdraft.name ? `<p class="note">${esc(t("knownAs", { name: gdraft.name, relation: gdraft.relation || "" }))}</p>` : ""}
      <p class="hint" id="err" role="alert"></p>
      <button class="btn push" data-act="g2">${t("next")}</button></main>`;
    return `<main>${head(3, t("gLoginTitle"), t("gLoginSub"))}
      <label class="field">${t("username")}<input id="g-user" value="${esc(gdraft.username || "")}" autocapitalize="off" autocomplete="username"></label>
      <label class="field">${t("password")}<input id="g-pass" type="password" autocomplete="new-password"></label>
      <p class="hint" id="err" role="alert"></p>
      <button class="btn push" data-act="gcreate">${icon("check")}${t("gCreate")}</button></main>`;
  },
  glink() {
    return `<main><div class="row appbar"><a class="iconbtn" href="#people" aria-label="${t("back")}">${icon("back")}</a><span class="eyebrow">${t("linkPerson")}</span></div>
      <h1>${t("gLinkTitle")}</h1><p class="muted">${t("gLinkSub")}</p>
      <div class="card"><label class="field">${t("theirUsername")}<input id="g-puser" autocapitalize="off" autocomplete="off"></label>
        <label class="field">${t("theirPassword")}<input id="g-ppass" type="password" autocomplete="off"></label></div>
      ${relationPicker("")}
      <p class="hint" id="err" role="alert"></p>
      <button class="btn push" data-act="glink">${icon("plus")}${t("linkPerson")}</button></main>`;
  },
  settings(pid) {
    const p = ((me && me.people) || []).find((x) => x.id === pid);
    return p ? `<main><div class="row appbar"><a class="iconbtn" href="#home" aria-label="${t("back")}">${icon("back")}</a><h1>${t("settings")}</h1></div>${settingsForm(p)}
      <button class="btn ghost" data-act="signout">${t("signOut")}</button></main>` : screens.signin();
  },
};
const RELATIONS = ["rel_son", "rel_daughter", "rel_spouse", "rel_grandchild", "rel_caretaker"];
function relationPicker(current) {
  const known = RELATIONS.find((k) => t(k) === current);
  const other = current && !known;
  return `<div class="field" style="display: flex; flex-direction: column; gap: 8px"><span style="font-size: 14px; font-weight: 600">${t("relationTo")}</span>
    <div class="chips" role="group">${RELATIONS.map((k) => `<button class="chip" data-rel="${k}" aria-pressed="${k === known}">${t(k)}</button>`).join("")}
      <button class="chip" data-rel="other" aria-pressed="${!!other}">${t("rel_other")}</button></div>
    <label class="field" id="rel-other-wrap" ${other ? "" : "hidden"}>${t("relOther")}<input id="g-rel-other" value="${other ? esc(current) : ""}"></label>
    </div>`;
}
function pickedRelation() {
  const on = app.querySelector("[data-rel][aria-pressed=true]");
  if (!on) return "";
  return on.dataset.rel === "other" ? document.getElementById("g-rel-other").value.trim() : t(on.dataset.rel);
}
const localDay = () => new Date().toLocaleDateString("en-CA");  // YYYY-MM-DD, this phone's day
function dayName(d) {
  if (d === localDay()) return t("todayWord");
  return new Date(d + "T12:00:00").toLocaleDateString(lang || "en-IN", { weekday: "short", day: "numeric", month: "short" });
}
// One line of the conversation log: what they said, what Dost said, what Dost did.
function logEntry(e, p) {
  const at = `<time datetime="${esc(e.at)}">${esc(fmt(e.at, true))}</time>`;
  if (e.who !== "action") {
    const who = e.who === "user" ? p.name : p.dost_name;
    return `<div class="entry">${at}<div class="msg ${e.who}"><b>${esc(who)}</b>${esc(e.text)}</div></div>`;
  }
  const a = e.args || {}, r = e.result || {};
  let key = "act_" + e.tool;
  if (e.tool === "call_family" && !r.calling) key = "act_call_failed";
  const text = STR.en[key] === undefined ? t("act_other", { tool: e.tool })
    : t(key, { what: a.what || "", when: r.when || "", minutes: a.minutes ?? "", who: r.calling || a.who || "" });
  const ic = e.tool === "call_family" ? "phone" : e.tool.includes("class") ? "school" : "bell";
  return `<div class="entry">${at}<div class="msg action">${icon(ic)}<span>${esc(text)}</span></div></div>`;
}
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
// What Dost is doing, in one chip under its name: waiting for its name, listening,
// thinking (dots), talking (bars), calling, reminding, or can't reach the server.
const STATE_ICON = { wait: "clock", name: "moon", listening: "mic", calling: "phone", reminder: "bell", off: "alert" };
const statusChip = (text) => `<div class="status" id="status" data-state="wait" role="status" aria-live="polite">
  <span class="sicon" aria-hidden="true">${icon("clock")}</span>
  <span class="dots" aria-hidden="true"><i></i><i></i><i></i></span>
  <span class="bars" aria-hidden="true"><i></i><i></i><i></i><i></i></span>
  <span id="stext">${text}</span></div>`;
function status(state, text) {
  const el = document.getElementById("status");
  if (!el) return;
  el.dataset.state = state;
  if (STATE_ICON[state]) el.querySelector(".sicon").innerHTML = icon(STATE_ICON[state]);
  if (text) el.querySelector("#stext").textContent = text;
}
// The circle's ring follows the microphone, so they can see Dost hears them.
const micLevel = (orb) => (level) => orb && orb.style.setProperty("--level", Math.min(1, level * 4).toFixed(2));
function err(msg) { const e = document.getElementById("err"); if (e) e.textContent = msg; }
function signOut() {
  conversation.stop(); api("/api/logout", { method: "POST" }).catch(() => {});
  token = null; me = null; store.del(TOKEN_KEY[mode]); go(mode === "guardian" ? "guardian" : "signin");
}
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
  const [route, arg, arg2, arg3] = (location.hash.slice(1) || "").split("/");
  useMode(GUARDIAN_ROUTES.includes(route) ? "guardian" : "senior");
  if (route !== "home" && route !== "voicesetup") conversation.stop();
  try {
    if (!route) { if (token && (await loadMe())) return go("home"); return go("voicesetup"); }
    if (route === "guardian" && token && (await loadMe())) return go("people");
    if (["people", "person", "glink"].includes(route) && !me) { if (!token) return go("guardian"); await loadMe(); }
    if (["home", "settings"].includes(route) && !me) { if (!token) return go("signin"); await loadMe(); }
    if (route === "home" || route === "voicesetup") health = await api("/api/dost/state");
    const html = await (screens[route] || screens.voicesetup)(arg, arg2, arg3);
    await show(html, location.hash !== shownHash);
    shownHash = location.hash;
    app.querySelector("h1")?.focus?.();
    after(route);
  } catch (e) { app.innerHTML = `<main><div class="banner attention">${icon("alert")}${esc(t("error", { msg: e.message }))}</div><button class="btn" onclick="location.reload()">↻</button></main>`; }
}
let health = { missing_keys: [] };
// Moving to another screen fades the old one out and the new one in (View Transitions
// where the phone's browser has them, a CSS fade otherwise). Redrawing the same
// screen (a chip picked, a reminder added) just swaps, with no flash.
let shownHash = null;
const calm = () => window.matchMedia("(prefers-reduced-motion: reduce)").matches;
async function show(html, moving) {
  app.dataset.arrive = moving ? "1" : "";  // the parts of a new screen ease in; a redraw stays still
  if (!moving || calm()) { app.innerHTML = html; return; }
  if (document.startViewTransition) {
    await document.startViewTransition(() => { app.innerHTML = html; }).updateCallbackDone;
    return;
  }
  app.innerHTML = html;
  app.firstElementChild?.classList.add("enter");
}
function after(route) {
  if (route === "person" && document.getElementById("summary")) {
    const [, pid] = location.hash.slice(1).split("/"), el = document.getElementById("summary");
    api(`/api/people/${encodeURIComponent(pid)}/summary?lang=${encodeURIComponent(lang || "en-IN")}`)
      .then((s) => { el.textContent = s.text || t("summaryNone"); el.classList.toggle("muted", !s.text); })
      .catch(() => { el.textContent = t("summaryFail"); });
  }
  if (route === "home") {
    const p = me.people[0], orb = document.getElementById("orb");
    const states = { connecting: ["wait", t("connecting")], ready: ["name", t("waiting")], ended: ["off", t("serverDown")],
      error: ["off", t("serverDown")], replaced: ["off", t("replaced")] };
    // Without the server's keys Dost can't hear or speak: say so instead of connecting.
    if (health.missing_keys.length) { status("off", t("keyNotSet")); return; }
    conversation.start({ user: p.id, keepAlive: true,
      onState: (s) => status(...(states[s] || ["wait", s])),
      onMicLevel: micLevel(orb),
      onMessage: (m) => {
        if (m.type === "heard") status("thinking", t("thinking"));
        if (m.type === "call") status("calling", t("callingName", { name: m.name }));
        if (m.type === "reminder_due") status("reminder", t("dostSpeaking"));
        if (m.type === "language") { setLang(m.value); me = null; }  // the screens follow the language they chose
      },
      onSpeaking: () => status("speaking", t("speaking")),
      onSpoken: () => status("listening", t("listening")) });
  }
  if (route === "voicesetup") {
    const chat = document.getElementById("chat"), st = document.getElementById("stext");
    const add = (who, text) => { chat.insertAdjacentHTML("beforeend", `<div class="bubble ${who === "Dost" ? "dost" : "you"}"><span>${esc(who.toUpperCase())}</span>${esc(text)}</div>`); chat.scrollTop = chat.scrollHeight; };
    if (health.missing_keys.length) { status("off", t("keyNotSet")); return; }
    // Where to go once Dost has said its line about the step: the line that starts
    // after the server's message (not one already playing), once it has finished.
    let next = null, lineStarted = false;
    const goAfterLine = (route) => { next = route; lineStarted = false; };
    const signin = location.hash.slice(1).split("/")[1] === "signin";
    conversation.start({ setup: signin ? { signin: true, lang } : true,
      onUser: (x) => { add("You", x); status("thinking", t("thinking")); }, onDost: (x) => add("Dost", x),
      onSpeaking: () => { status("speaking", t("speaking")); if (next) lineStarted = true; },
      onSpoken: () => { status("listening", t("listening")); if (next && lineStarted) { const r = next; next = null; go(r); } },
      onMicLevel: micLevel(document.getElementById("orb")),
      onState: (s) => status(...({ connecting: ["wait", t("connecting")], ready: ["listening", t("listening")],
        ended: ["off", t("serverDown")], error: ["off", t("serverDown")] }[s] || ["wait", s])),
      onMessage: (m) => {
        if (m.type !== "setup") return;
        if (m.step === "language") setLang(m.value);
        if (m.step === "signed_in") { keepToken(m.token); if (m.person) setLang(m.person.language); me = null; goAfterLine("home"); }
        if (m.step === "kind") { draft.kind = m.value; saveDraft(); }
        if (m.step === "mode" && m.value === "screen") { draft.language = lang; saveDraft(); goAfterLine("about"); }
        if (m.step === "done") {
          keepToken(m.token); store.del("draft");
          if (m.voice_learnt) goAfterLine("home");
          else st.innerHTML = `${esc(t("learningVoice"))} · <a href="#home">${t("next")}</a>`;
        }
        if (m.step === "voice") goAfterLine("home");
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
    if (d.day) return go(`person/${location.hash.slice(1).split("/")[1]}/log/${d.day}`);
    if (d.lang) { setLang(d.lang); return render(); }
    if (d.rel) {
      app.querySelectorAll("[data-rel]").forEach((x) => x.setAttribute("aria-pressed", x === b));
      document.getElementById("rel-other-wrap").hidden = d.rel !== "other";
      if (d.rel === "other") document.getElementById("g-rel-other").focus();
      return;
    }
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
      keepToken(r.token); delete draft.password; store.del("draft"); await loadMe(); return go("voice");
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
    if (a === "signin" || a === "gsignin") {
      const r = await api("/api/login", { method: "POST", body: JSON.stringify({ username: document.getElementById("s-user").value, password: document.getElementById("s-pass").value }) });
      // A guardian login typed on the person's side opens the guardian view, and keeps the person signed in.
      if (r.role === "guardian") { keepToken(r.token, "guardian"); return go("people"); }
      if (a === "gsignin") { api("/api/logout", { method: "POST", headers: { Authorization: "Bearer " + r.token } }).catch(() => {}); return err(t("notGuardian")); }
      keepToken(r.token); await loadMe();
      if (!lang && me.people[0]) setLang(me.people[0].language);
      return go("home");
    }
    if (a === "g1") {
      const v = (id) => document.getElementById(id).value.trim();
      const relation = pickedRelation();
      if (!v("g-name")) return err(t("yourName"));
      if (!/^\+?[0-9 ]{6,16}$/.test(v("g-phone"))) return err(t("yourPhone"));
      if (!relation) return err(t("relationTo"));
      Object.assign(gdraft, { name: v("g-name"), phone: v("g-phone"), relation }); store.set("gdraft", gdraft);
      return go("gsetup/2");
    }
    if (a === "g2") {
      const u = document.getElementById("g-puser").value.trim(), pw = document.getElementById("g-ppass").value;
      if (!u || !pw) return err(t("theirPassword"));
      gdraft.person_username = u; gpass.person = pw; store.set("gdraft", gdraft);
      return go("gsetup/3");
    }
    if (a === "gcreate") {
      const u = document.getElementById("g-user").value.trim(), pw = document.getElementById("g-pass").value;
      if (!u || pw.length < 8) return err(t("password"));
      if (!gpass.person) return go("gsetup/2");  // the app was reopened: ask for their password again
      gdraft.username = u; store.set("gdraft", gdraft);
      const r = await api("/api/guardian/setup", { method: "POST", body: JSON.stringify({ ...gdraft, password: pw, person_password: gpass.person }) });
      keepToken(r.token, "guardian"); delete gpass.person; gdraft = {}; store.del("gdraft");
      return go("people");
    }
    if (a === "glink") {
      const u = document.getElementById("g-puser").value.trim(), pw = document.getElementById("g-ppass").value, relation = pickedRelation();
      if (!u || !pw) return err(t("theirPassword"));
      if (!relation) return err(t("relationTo"));
      await api("/api/guardian/link", { method: "POST", body: JSON.stringify({ relation, person_username: u, person_password: pw }) });
      me = null; return go("people");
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
      await loadMe(); return go(mode === "guardian" ? "people" : "signin");
    }
  } catch (x) { err(x.message); }
});

window.addEventListener("hashchange", render);
fetch("./strings.json").then((r) => r.json()).then((s) => { STR = s; render(); });
