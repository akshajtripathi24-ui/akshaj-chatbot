# The PC version

`brain/` is an exact copy of [Pi Self-Learning AI](https://github.com/akshajtripathi24-ui/pi-self-learning-ai), with every file unchanged. To update it, run `python pc/update_brain.py <folder of that repo>`. Never edit files in `brain/`: change them in that repo first.

| File | What it does |
|---|---|
| `app.py` | Starts the brain on a PC: stands in for the Linux-only parts, keeps it on this computer only, and adds the skin |
| `connect.py` | Connectors: signing in, Google, your own, and the public list |
| `more_skills.py` | 30 more built-in skills |
| `winjob.py` | On Windows, limits the memory, time and programs of code it runs |
| `skin/` | The modern look: colors, layout, and line icons instead of emojis |
| `tests/` | Checked on a real Windows computer by GitHub Actions |
