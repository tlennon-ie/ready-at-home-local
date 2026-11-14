---
name: rah-offline-library
description: Choose and track the offline downloads (maps, medical, faith texts, books, music, local AI, Kiwix) that fit the user's device, storage and beliefs, using the handbook's catalogue and official links.
---

# Offline library planner

The catalogue (`site/data/catalog.json`, 66 items) is the same list the app shows under Library, with sizes, licences, requirements and official links. Nothing here downloads for the user.

## Steps

1. Ask (or read from `profile.local.json`): device (phone, tablet, laptop, Raspberry Pi), free storage in GB, Android or iPhone, country, and which categories matter: `medical`, `survival`, `education`, `books`, `faith`, `music`, `maps`, `ai`, `apps`.
2. **Faith texts:** ask which traditions the person wants, don't assume. Include only what they ask for; the catalogue's faith category lists public-domain or free-to-copy translations (check each item's `licence`).
3. Generate a plan: `python scripts/library.py plan --storage-gb <N> [--device phone|computer] [--categories ...] --write` (saves `library/PLAN.md`, private).
4. For each chosen item show how to get it: `python scripts/library.py show <id>` prints the official links and install steps. Present the links exactly as the catalogue has them.
5. Tell them to download on Wi-Fi, ideally on a laptop, copy big files to an SD card or USB drive, keep 20% spare space, and **test in airplane mode**. Tick items off with `python scripts/library.py done <id>`; `status` shows progress.
6. Local AI: explain it clearly. The handbook covers *how to run* a local model (PocketPal AI, Google AI Edge Gallery, Ollama, LM Studio). Small phone models are limited, can be wrong, and drain the battery. Use them for explaining and summarising, never as a substitute for the first-aid steps.
7. Remind them to refresh downloads every six months.

## Rules

- Recommend only items in the catalogue, with their licence shown. If something isn't there, say it isn't covered, don't invent a link.
- Mention paid extras where the catalogue notes them.
