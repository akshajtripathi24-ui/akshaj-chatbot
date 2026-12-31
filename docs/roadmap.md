# Roadmap

What's being built, in order. Each work session takes the next open item, builds it, tests it, publishes it, and ticks it off here. An item is only ticked when a test proves it works.

## Rules
- Files in `pc/brain` stay an exact copy of Pi Self-Learning AI. Changes go around it.
- **After every feature, run the full bug check** (Akshaj asked for this, Dec 30 2026), and fix everything it finds before starting the next one:
  0. `bash tools/check.sh <python>` runs 1 to 4 and stops at the first failure. Only push when it says "Everything passed."
  1. `npm test`
  2. `node tests/browser/website.mjs`: clicks through the whole website
  3. `python pc/tests/test_pc.py`, `test_features.py`, `test_connect_chat.py`, `test_convert.py`, `test_workshop.py`, `test_school.py`, `test_studio.py`, `test_home.py`, `test_keep.py`, `test_coding.py`, `test_science.py`, `test_puzzles.py`, `test_writing.py`, `test_making.py`, `test_weblab.py`, `test_tunes.py`, `test_training.py`, `test_platform.py`, `test_accuracy.py`, `test_makers.py`, `test_pictures.py`, `test_assistant.py`, `test_brains.py`, `test_helpers.py`, `test_last.py`, `test_video.py`, `test_voices.py`, `test_versions.py`, `test_everyday.py`, `test_accounts.py` and `test_personal.py`
  4. `node tests/browser/chatpage.mjs <python>` (the chat page), `node tests/browser/pages.mjs <python>` (all the other pages), `node tests/browser/browsers.mjs <python>` (Firefox, WebKit and Edge) and `node tests/browser/pc.mjs <python>`: makes an account and opens every page, on a computer and a phone
  5. Look at screenshots of what changed, and add a check for the new feature and for every bug found.
- The GitHub tests (Windows too) must pass after it. If they fail, fix that first.
- Keep the look clean: line icons, no emojis, plain words.
- **Every update for the PC gets a new number:** add it on top of `pc/versions.json` with what's new in plain words, and write the commit of the one before it (the last one with green tests) in its row. The app only shows versions that passed.
- Real problems go in the project page's build log. Say honestly what isn't tested.
- Nothing that costs money, needs a new account, or changes the privacy promises, without asking Akshaj first.

## Done
- [x] Website: chat, projects, files, search, research, think mode, training, accounts on one device
- [x] PC version: all of Pi Self-Learning AI, with the modern look
- [x] Connectors, your own connectors, and 38 skills
- [x] Pictures
- [x] Voice
- [x] PC: every page checked signed in, in dark, light and phone size. Making an account works, and Settings has tabs
- [x] PC: all 700 Pi features sorted by what works on a PC ([the list](pi-features.md))
- [x] PC: dates, PDFs, photos, fonts and memory readings fixed for Windows
- [x] PC: 3D models, STEP files for CAD programs, and print files (G-code)
- [x] PC: Arduino sketches are checked and compiled for the Uno, Nano and Mega
- [x] PC: it always knows its own name
- [x] A full bug check that clicks through everything, on GitHub too
- [x] PC: two or more Google accounts, and connectors that work from plain requests, with no @ needed
- [x] PC: converting documents and spreadsheets, and PDFs without LibreOffice
- [x] PC: circuit boards with KiCad, with factory files, a schematic and a 3D view
- [x] PC: photo questions, tested with a real vision model
- [x] PC: type @ in a chat to pick a connector
- [x] PC: edit files on GitHub, changing only the lines you ask about
- [x] PC: self-training writes better questions, and trains a helper brain on the PC itself

## Next
Akshaj said on Dec 31 2026 to start the website items, in this order. Leave the Pi alone.

What he chose: reminders ring while the page is open, with a calendar file for the rest. Skills: all of the PC version's 38 that can work on a website, and visitors can make their own.

- [x] PC: move more features from "should work" to "tested on Windows" (see `docs/pi-features.md`). Left: the new look (396, 501) and iPhone edges (520) need a person; smart home, weather station and stock tracker (177, 270, 271, 273) need those devices; 493 and 496 are about the Pi's own hardware
- [x] Website: timers, to-do lists and reminders, from plain sentences and on a Planner page
- [x] Website: all 38 skills, and visitors can make their own
- [x] Website: hands-free voice conversations (you interrupt it by tapping: a browser can't listen and talk at the same time without hearing itself)
- [x] PC: updates with one click, older versions, and a rescue when a version doesn't start
- [x] PC: better reading voices (Kokoro), an MP3 of any answer, and real voices for practicing Spanish, French, Hindi, Italian and Portuguese
- [x] PC: the 500 extra features, in tested groups of 10 to 30, listed in `docs/extra-features.md` (all 500 done: electronics and robots, school, making videos, everyday life, programming, science, games and puzzles, writing, building and 3D printing, websites and networks, music and sound). `python tools/extra_list.py` writes the list from the tests.

## Needs Akshaj
- Switch on Google and email sign-in for the website: [the steps](accounts.md)
- Report anything that breaks on his own PC (it runs there since Dec 30 2026)
