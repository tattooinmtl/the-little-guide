# The Little Guide

A small vertical window that consults the Hitchhiker’s Guide to the Galaxy and occasionally tells you not to panic.

It opens at 360×640 (scaled YouTube Short size), shows a pixelated robot face, and speaks with MiniMax’s high-speed speech model.

## Setup

```bash
pip install pygame requests
```

Edit `settings.json` and put your MiniMax API key in `"api_key"`.

Then:

```bash
python butter_bot.py
```

Type a message and press Enter. The Guide replies in its usual digressive style. If it senses frustration, it overlays **Don’t Panic** in large friendly letters.

Face images go in an `imagine_images/` folder next to the script (fallbacks exist if they are missing).

Don’t Panic.
