// Copies the app into the website's repo: node tools/publish.mjs ../akshajtripathi24-ui.github.io
import { cpSync, rmSync, readdirSync, existsSync } from "node:fs";
const site = process.argv[2];
if (!site || !existsSync(site + "/projects.json")) throw new Error("Give the folder of the website's repo.");
const to = site + "/akshaj-chatbot", skip = new Set([".git", "node_modules", "tests", "tools", "pc", ".github", ".gitignore", "docs", "package.json", "firestore.rules", "LICENSE", "README.md"]);
rmSync(to, { recursive: true, force: true });
for (const f of readdirSync(".")) if (!skip.has(f)) cpSync(f, `${to}/${f}`, { recursive: true });
