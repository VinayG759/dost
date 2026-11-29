// Dost's voice client, shared by the web page and the Android app.
// Contract with the server (bot.py): same-origin /ws?user=<profile>,
// Pipecat ProtobufFrameSerializer, mic 16 kHz in, voice 24 kHz out, RTVI.
// The server ends a session on purpose with an "end" message (e.g. replaced).
import { PipecatClient } from "@pipecat-ai/client-js";
import { WebSocketTransport, ProtobufFrameSerializer } from "@pipecat-ai/websocket-transport";

// setup: false, true (setup by voice), or { signin: true, lang } to sign in by voice.
export function wsUrl(user, base = location, setup = false, token = "") {
  const proto = base.protocol === "https:" ? "wss" : "ws";
  const extra = setup && typeof setup === "object"
    ? Object.entries(setup).filter(([, v]) => v).map(([k, v]) => `&${k}=${encodeURIComponent(v === true ? 1 : v)}`).join("") : "";
  const q = setup ? "setup=1" + extra : `user=${encodeURIComponent(user || "")}&token=${encodeURIComponent(token || "")}`;
  return `${proto}://${base.host}/ws?${q}`;
}

// Starts a conversation. Callbacks: onState("connecting"|"ready"|"ended"|"error"),
// onUser(text), onDost(text) once per sentence, onSpeaking() when Dost starts
// speaking, onSpoken() when it stops, onMicLevel(0..1) about ten times a second, onMessage(data) for the server's own messages (setup steps,
// reminder_due, call, end). Returns { stop } (a promise once fully closed).
export async function startDost({ user, token, setup = false, server, onState = () => {}, onUser = () => {},
  onDost = () => {}, onSpeaking = () => {}, onSpoken = () => {}, onMicLevel = () => {}, onMessage = () => {} }) {
  const transport = new WebSocketTransport({
    serializer: new ProtobufFrameSerializer(),
    recorderSampleRate: 16000,
    playerSampleRate: 24000,
  });
  let stopped = false;
  const client = new PipecatClient({
    transport,
    enableMic: true,
    enableCam: false,
    callbacks: {
      onBotReady: () => onState("ready"),
      onDisconnected: () => { if (!stopped) onState("ended"); },
      onUserTranscript: (d) => d.final && onUser(d.text),
      // Each sentence comes as "new", then "in-progress"/"completed": show it once.
      onBotOutput: (d) => d && d.text && (!d.spoken_status || d.spoken_status === "new") && onDost(d.text),
      onBotStartedSpeaking: () => onSpeaking(),
      onLocalAudioLevel: (level) => onMicLevel(level),
      onBotStoppedSpeaking: () => onSpoken(),
      onError: () => onState("error"),
      onServerMessage: (data) => onMessage(data),
    },
  });
  onState("connecting");
  await client.connect({ wsUrl: wsUrl(user, server || location, setup, token) });
  return { stop: () => { stopped = true; return client.disconnect(); } };
}
