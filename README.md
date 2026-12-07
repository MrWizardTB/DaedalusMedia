# Daedalus media

Videos, images and real screenshots of [Daedalus](https://mrwizardtb.github.io): free, open-source IDEs for every family of languages. They are also on the website at https://mrwizardtb.github.io/media/.

## 5.0 Beta 2 (`5.0-beta2/`)

| Folder | What is in it |
|---|---|
| `videos/` | 5 narrated films, 1920×1080: overview, editions, Academy, Local History, editor keys (`silent/` has the earlier versions without a voice) |
| `images/` | 10 release images (1920×1080, one square) |
| `images/products/` | one image for each app: 13 IDEs, Academy and Pad |
| `captures/` | real screenshots and 6-second clips of every app, from the 5.0 Beta 2 release builds |
| `src/` | the HTML every image and film is drawn from, and the narration (`voice/script.json`) |
| `tools/` | `capture.sh` (runs each app on an invisible X screen and captures it), `render-voiced.sh`, and the sample projects the apps open |
| `Explainer.md` | the facts every word in the media comes from |

How it is made:
- **Images:** HTML rendered with Playwright (`src/shoot.py`).
- **Films:** a frame-by-frame HTML scene engine, rendered with Playwright and ffmpeg.
- **Voice:** recorded locally with [Piper](https://github.com/rhasspy/piper) (voice `en_US-ryan-high`).
- **Scene-change sound:** a "whoosh" from the earshot launch kit (MIT).
- **Screenshots:** captured from the published 5.0 Beta 2 Linux builds on Xvfb.

Use these freely to write about, teach or share Daedalus.
