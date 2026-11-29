// The app loads Dost from the server, so the screens, the voice link and the
// accounts all come from one place (decision 37). The address is set at build
// time: DOST_SERVER_URL=https://<railway-app> npm run sync
import type { CapacitorConfig } from "@capacitor/cli";

const url = process.env.DOST_SERVER_URL || "http://10.0.2.2:7860"; // emulator -> laptop

const config: CapacitorConfig = {
  appId: "in.dost.app",
  appName: "Dost",
  webDir: "www",
  server: { url, cleartext: url.startsWith("http://") },
  android: { allowMixedContent: false },
  plugins: { LocalNotifications: { iconColor: "#024950" } },
};

export default config;
