// Lists the app's files, so the Windows setup knows what to download.
import { readdirSync, writeFileSync } from "node:fs";
const js = readdirSync("js").filter((f) => f.endsWith(".js")).map((f) => "js/" + f);
writeFileSync("files.json", JSON.stringify(["chat.html", "chat.css", "signin.html", "features.html", "features.json", "icon.svg", "server.ps1", ...js], null, 1) + "\n");
