# 💬 Akshaj Chatbot

**Chat now: https://akshajtripathi24-ui.github.io/akshaj-chatbot/chat.html** · [Project page and build log](https://akshajtripathi24-ui.github.io/akshaj-chatbot/) · [Every feature](https://akshajtripathi24-ui.github.io/akshaj-chatbot/features.html)

An AI chatbot that runs on your own computer: saved chats, projects, files, think mode, search, research, voice, running code, and a Training tab where it quizzes itself on Wikipedia. It's free, and your chats stay on your device.

The brain is [Qwen](https://huggingface.co/Qwen), an open model by Alibaba (Apache 2.0). This project didn't train it: it's the app around it. The training rules come from my [Pi Self-Learning AI](https://github.com/akshajtripathi24-ui/pi-self-learning-ai).

## In your browser
Open the link and click **Start**. The model downloads once and stays in the browser.

| Model | When it's used |
|---|---|
| Qwen3.5 0.8B | Fast, on a graphics chip (WebGPU) |
| Qwen3 0.6B | Fast, on computers without a usable graphics chip |
| Qwen3 1.7B | Smarter, needs a good graphics chip |

## On a Windows PC
Paste this into PowerShell. It installs [Ollama](https://ollama.com) if needed, asks which model you want, and adds a desktop shortcut. It hasn't been tested on Windows yet, only with PowerShell on Linux.

```powershell
irm https://akshajtripathi24-ui.github.io/akshaj-chatbot/setup-laptop.ps1 | iex
```

To remove it, uninstall Ollama in Windows Settings, then delete `%LOCALAPPDATA%\AkshajChatbot`, `%USERPROFILE%\.ollama` and the shortcut.

## What leaves your device
- **Search words**, if you allow searching: to Wikipedia, and sometimes Stack Overflow, GitHub, Hacker News or Crossref.
- **Your voice**, if you use Talk: some browsers send it to Google or Microsoft to turn it into text.
- The model and code libraries are downloaded from Hugging Face and jsDelivr.

## The files
| File | What it does |
|---|---|
| `js/persona.js` | Who the chatbot is. Edit this to change its personality |
| `js/prompt.js` | What the model is told, and the format that fits each question |
| `js/app.js` | The chat page |
| `js/engines.js`, `js/model-worker.js` | Running the model in the browser, or with Ollama |
| `js/tools.js` | Exact math, dates, units and more |
| `js/search.js`, `js/train.js` | Search and research, and the self-training |
| `js/files.js`, `js/panel.js`, `js/chart.js` | Reading files, and the preview panel |
| `js/accounts.js`, `js/cloud.js`, `firestore.rules` | Accounts ([how to switch on sign-in](docs/accounts.md)) |
| `setup-laptop.ps1`, `server.ps1` | The Windows version |

Run the tests with `npm test` (Node 22 or newer). To put a change on the website, run `node tools/publish.mjs ../akshajtripathi24-ui.github.io`, then commit both repos.

MIT License.
