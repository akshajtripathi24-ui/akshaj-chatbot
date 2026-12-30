# Roadmap

What's being built, in order. Each work session takes the next open item, builds it, tests it, publishes it, and ticks it off here. An item is only ticked when a test proves it works.

## Rules
- Files in `pc/brain` stay an exact copy of Pi Self-Learning AI. Changes go around it.
- Run `npm test` and `pc/tests/test_pc.py` before publishing. The GitHub tests (Windows too) must pass after it. If they fail, fix that first.
- Keep the look clean: line icons, no emojis, plain words.
- Real problems go in the project page's build log. Say honestly what isn't tested.
- Nothing that costs money, needs a new account, or changes the privacy promises, without asking Akshaj first.

## Done
- [x] Website: chat, projects, files, search, research, think mode, training, accounts on one device
- [x] PC version: all of Pi Self-Learning AI, with the modern look
- [x] Connectors, your own connectors, and 38 skills
- [x] Pictures
- [x] Voice
- [x] PC: every page checked signed in, in dark, light and phone size. Making an account works, and Settings has tabs

## Next
- [ ] PC: list all 700 Pi features as works on PC, needs a program, or needs a Pi, checked by tests where possible
- [ ] PC: 3D models (OpenSCAD)
- [ ] PC: Arduino compiling (arduino-cli)
- [ ] PC: document converting (Pandoc)
- [ ] PC: circuit boards (KiCad)
- [ ] PC: ask about photos with the vision part of the model
- [ ] PC: train the helper brain on the PC itself
- [ ] PC: type @ in a chat to pick a connector from a list
- [ ] PC: a GitHub test that clicks through making an account in a real browser, so it can't break again
- [ ] Website: use skills there too
- [ ] Website: hands-free voice conversations
- [ ] Website: timers, to-do lists and reminders
- [ ] Both: the 500 extra features, in tested groups of 10 to 25, listed in `docs/extra-features.md`

## Needs Akshaj
- Switch on Google and email sign-in for the website: [the steps](accounts.md)
- Try the PC version on his own computer, and report anything that breaks
