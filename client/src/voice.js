// Dost's voice client, shared by the web page and the Android app.
// Contract with the server (bot.py): same-origin /ws?user=<profile>,
// Pipecat ProtobufFrameSerializer, mic 16 kHz in, voice 24 kHz out, RTVI.
// Close codes: 4001 = key not set, 4002 = replaced by a newer connection.
import { PipecatClient, RTVIEvent } from "@pipecat-ai/client-js";
import { WebSocketTransport, ProtobufFrameSerializer } from "@pipecat-ai/websocket-transport";

export function wsUrl(user, base = location, setup = false, token = "") {
  const proto = base.protocol === "https:" ? "wss" : "ws";
  const q = setup ? "setup=1" : `user=${encodeURIComponent(user || "")}&token=${encodeURIComponent(token || "")}`;
  return `${proto}://${base.host}/ws?${q}`;
}

// Starts a conversation. Callbacks: onState("connecting"|"ready"|"ended"|"replaced"|"key-not-set"|"error"),
// onUser(text), onDost(text). Returns { stop }.
export async function startDost({ user, token, setup = false, server, onState = () => {}, onUser = () => {}, onDost = () => {}, onMessage = () => {} }) {
  const transport = new WebSocketTransport({
    serializer: new ProtobufFrameSerializer(),
    recorderSampleRate: 16000,
    playerSampleRate: 24000,
  });
  let finished = false;
  const client = new PipecatClient({
    transport,
    enableMic: true,
    enableCam: false,
    callbacks: {
      onBotReady: () => onState("ready"),
      onDisconnected: () => { if (!finished) onState("ended"); },
      onUserTranscript: (d) => d.final && onUser(d.text),
      // Each sentence comes as "new", then "in-progress"/"completed": show it once.
      onBotOutput: (d) => d && d.text && (!d.spoken_status || d.spoken_status === "new") && onDost(d.text),
      onError: () => onState("error"),
      onServerMessage: (data) => onMessage(data),
    },
  });
  onState("connecting");
  await client.connect({ wsUrl: wsUrl(user, server || location, setup, token) });

  // The transport reconnects on its own; codes 4001/4002 must stop it, or two tabs fight forever.
  const ws = transport._ws || transport.ws;
  if (ws && ws.addEventListener) {
    ws.addEventListener("close", (ev) => {
      if (ev.code === 4002 || ev.code === 4001) {
        finished = true;
        onState(ev.code === 4002 ? "replaced" : "key-not-set");
        client.disconnect();
      }
    });
  }
  return { stop: () => { finished = true; return client.disconnect(); } };
}

export { RTVIEvent };
