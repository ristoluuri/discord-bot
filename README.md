# Crypto Discord Bot

This project is an **asynchronous Discord scraping bot** that tracks the member counts of Discord servers via invite codes and saves daily snapshots for historical analysis. It is designed to run continuously, automatically updating data every 24 hours.

## Features

- Fetches member counts from multiple Discord invite codes using **Playwright**.
- Saves daily snapshots in JSON format for historical tracking.
- Merges new data with existing snapshots if they already exist for the day.
- Designed to work in both **development** and **PyInstaller executable** environments.
- Fully asynchronous to efficiently scrape multiple servers.

## Files

- `crypto-discord-bot.py` – Main bot script that handles scraping and snapshot storage.
- `invite_codes.json` – JSON file containing a list of Discord invite codes to track.
- `daily_snapshots.json` – JSON file storing historical daily member counts.
- `README.md` – This file.

## Tech Stack

- **Language:** Python 3.10+
- **Libraries:** `asyncio`, `playwright`
- **Browser automation:** Playwright with headless Chromium

## Usage

# 1. Install dependencies:

```bash
pip install playwright
playwright install
```

# 2. Prepare invite codes:

Create or update invite_codes.json with a list of Discord invite codes:

```bash
[
  "inviteCode1",
  "inviteCode2",
  "inviteCode3"
]
```

# 3. Run the bot:

```bash
python crypto-discord-bot.py
```

The bot will scrape member counts and update daily_snapshots.json every 24 hours.

# Notes

Designed to work on both Windows and Linux.

Uses Playwright’s headless mode for efficient scraping.

Can be packaged into an executable using PyInstaller if needed.

# About Me

Self-taught developer building automation tools and data tracking bots.
This project demonstrates skills in asynchronous programming, web scraping, and data persistence, all in a practical real-world scenario.