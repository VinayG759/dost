// The screens ship inside the app and run from http://localhost, which Android
// treats as a secure page, so the microphone works. They call the Dost server at
// the address in www/config.js, written at build time:
//   DOST_SERVER_URL=https://<railway-app> npm run sync
import type { CapacitorConfig } from "@capacitor/cli";

const config: CapacitorConfig = {
  appId: "in.dost.app",
  appName: "Dost",
  webDir: "www",
  server: { androidScheme: "http", cleartext: true },
  plugins: { LocalNotifications: { iconColor: "#024950" } },
};

export default config;
