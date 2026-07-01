# Telegram Bot (Python)

## Overview
A Telegram bot built with Python that shows a reply keyboard in groups (or private chat) when a trigger keyword is detected.

## Features
- Auto-shows keyboard when trigger keywords are detected (e.g., "សួស្តី", "hello", "hi", "ជំនួយ", "help")
- Works in both **group chats** and **private chats**
- Keyboard buttons: ព័ត៌មាន, ទំនាក់ទំនង, ជំនួយ, ត្រឡប់
- `/setkeyword` command to change trigger keywords at runtime

## Commands
- `/start` — Start the bot and show keyboard
- `/help` — Show usage instructions
- `/setkeyword word1 word2 ...` — Change trigger keywords

## Setup
1. Get a bot token from @BotFather on Telegram
2. Set `TELEGRAM_BOT_TOKEN` in Replit Secrets
3. Add the bot to your group and grant it **admin** or allow it to read messages
4. Run the bot workflow

## Required Secret
- `TELEGRAM_BOT_TOKEN` — Your bot token from @BotFather

## User Preferences
- Language: Khmer (ភាសាខ្មែរ) + English
- Framework: python-telegram-bot
