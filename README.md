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
| Qwen3.5 2B | Smarter, needs a graphics chip |

## On a Windows PC
The PC version is my whole [Pi Self-Learning AI](https://github.com/akshajtripathi24-ui/pi-self-learning-ai) (every file, in `pc/brain`) with a modern look and a bigger model. Paste this into PowerShell. It asks which model you want, installs everything, and adds a desktop shortcut:

```powershell
irm https://akshajtripathi24-ui.github.io/akshaj-chatbot/setup-laptop.ps1 | iex
```

Which of the Pi's 700 features work on a PC is [listed here](docs/pi-features.md).

Updates are in Settings, under Computer: one click, and you can go back to an older version. Running the command again updates it too, and adds bigger tools. Your chats and settings are kept. Only that computer can open it.

**On top of the Pi's features, it has:**
- **Converting files:** Word, PDF, web pages, e-books, RTF, LaTeX and Markdown, and Excel, ODS and CSV. Turning slides into a PDF needs LibreOffice, which is free.
- **Self-training:** collects facts checked against Wikipedia, and once a day teaches them to a small helper brain of its own, if you say yes in the setup. The helper brain has to pass an exam, or it's undone. It isn't used for normal answers. Type "ask the helper brain:" to try it.
- **Video page:** 27 tools that edit your videos on your PC, like trimming, cutting out silences, vertical for Shorts, captions, music that gets quieter while you talk, and green screen. Your original is never changed.
- **Things it keeps for you:** a shopping list, habits, birthdays, countdowns, spending, who owes what, and where you put things. Locked with your sign-in.
- **Programming help:** finds mistakes in Python you paste, explains Python and Arduino errors, spots passwords before you share code, and 39 more. It never runs what you paste unless you ask.
- **Games page:** 20 games that work without internet, like chess against the computer, sudoku, falling blocks and word guess.
- **Writing page:** marks spelling, grammar and style while you type, with the reason. Drafts are locked with your sign-in, and it saves Word files the way schools want them.
- **Parts page:** 20 ready-made parts for a 3D printer. Set the sizes with sliders, turn it in 3D, and download an STL, 3MF or STEP file. Needs the 3D tools from the setup.
- **Network page:** checks a website (links, pictures, phones, search engines, safety, speed), finds out what's wrong with your internet, and shows ping, DNS, Wi-Fi signal and the devices on your network.
- **Music page:** makes loops with drums, melody, chords and bass, and saves them as sound, MIDI or Arduino code. Also a piano, chord and scale finder, tuner, metronome, ear training and a sound editor.
- **Exact tools:** 370, with word finders, secret codes and puzzle solvers, and 50 for chemistry, biology, physics, space and lab work. For the workshop: voltage dividers, LiPo levels, servo torque and gear ratios. For school: grades and GPA, what you need on the final, reading level, chemistry, Punnett squares and more. The [whole list](docs/extra-features.md) grows to 500 extra features.
- **Connectors:** GitHub, Gmail, Google Calendar, Drive, Notion, Canva and more, a search of the public MCP connector list, and a form to build your own from any web service. Reading happens straight away. Anything that could change something asks first. Just ask, like "show my GitHub repos": no @ needed. You can connect more than one Google account. It can change files in your GitHub repos, and shows you the exact lines first.
- **30 more skills** for school, building and coding, YouTube, planning and everyday things (`pc/more_skills.py`).
- **Pictures,** if you say yes in the setup. Powered by Stability AI: SD-Turbo is free for personal use under the [Stability AI Community License](https://huggingface.co/stabilityai/sd-turbo/blob/main/LICENSE.md).
- **Voice,** if you say yes in the setup: Whisper listens, and 11 natural voices (Kokoro) or a quick one (Piper) read answers aloud, all on your PC. Any answer can be saved as an MP3.
- **3D models,** if you say yes in the setup: STL, 3MF, OBJ and STEP files, and G-code for a 3D printer. Uses OpenSCAD, OCP and PrusaSlicer.
- **Arduino,** if you say yes in the setup: checks and compiles sketches for the Uno, Nano and Mega, and points at the line with the mistake.
- **Circuit boards,** if you say yes in the setup (it needs 5 GB): LED boards, a 555 blinker, regulators, motor drivers, breakouts, Arduino Nano boards and Uno shields. You get Gerbers, a parts list, a schematic and a 3D view, checked by KiCad.

**Not on the PC:** The Pi's camera, smart speaker and SD card care need a Pi.

GitHub checks the setup and the app on a real Windows computer after every change (`.github/workflows/test.yml`).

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
| `pc/`, `setup-laptop.ps1` | The PC version ([how it works](pc/README.md)) |

Run the tests with `npm test` (Node 22 or newer). To put a change on the website, run `node tools/publish.mjs ../akshajtripathi24-ui.github.io`, then commit both repos.

MIT License.

The word lists are ENABLE, the CMU Pronouncing Dictionary and WordNet 3.0. Their licenses are in [pc/NOTICE.txt](pc/NOTICE.txt).
