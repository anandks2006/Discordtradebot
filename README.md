# Discordtradebot

A Python-based Discord bot that brings market information, trading-related news, portfolio utilities, and price alerts into a Discord server.

## Features represented in the codebase

- Discord bot entry point with extension-based command modules
- Market/news and stock-related cogs
- Portfolio and alert data persistence using SQLite
- Chart generation and market-data utilities

## Project layout

| Path | Purpose |
|---|---|
| `main.py` | Bot startup and extension loading |
| `cogs/` | Discord command and event extensions |
| `database/db_manager.py` | Async SQLite persistence |
| `utils/` | Market-data and chart helpers |
| `tests/` | Development and regression scripts |
| `requirements.txt` | Python dependencies |
| `.env.example` | Environment variable template |

## Setup

Use Python 3.10+ and install dependencies:

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

python -m pip install -r requirements.txt
```

Create a local `.env` file from the template and set your own Discord bot token and channel IDs:

```bash
# Windows
copy .env.example .env

# macOS/Linux
cp .env.example .env
```

Then start the bot:

```bash
python main.py
```

## Security and data handling

- Never commit `.env`, bot tokens, API keys, or channel-specific deployment configuration.
- The bot's SQLite database stores user portfolio, wallet, privacy, and alert records. Keep runtime database files local and protect backups.
- Do not publish real user records or wallet addresses in test fixtures, logs, screenshots, or issue reports.
- If a token has ever been committed or shared, revoke/regenerate it in the relevant provider dashboard. Removing the file from the latest commit does not remove it from Git history.

## Status

This README describes the visible repository structure and code paths. It is not a security audit, financial recommendation, or guarantee that every integration is currently operational.
