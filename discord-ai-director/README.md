# Translator Bot — Project Zero

A self-hosted Discord bot that privately translates messages for each server member into their selected language. It also retains the Project Zero task-management slash commands.

## Architecture

- Python 3.12+
- discord.py 2.x (slash commands)
- SQLite for tasks and audit history
- OpenAI-compatible free-tier inference API (provider configurable)
- Oracle Cloud Infrastructure Always Free VM for hosting
- Automatic language detection and translation through the configured AI provider

## Current MVP commands

- `/tasks` — list open tasks
- `/task_add` — add a task (director/admin only)
- `/claim` — claim a task
- `/done` — submit a task for review (does not mark it verified)
- `/ask` — ask the AI assistant
- `/language` — choose Slovak, Spanish, English, or turn private translations off

The bot is an assistant, not an autonomous authority. It must not close research tasks as verified, publish findings, change priorities, or assign members without explicit approval from an authorized human.

## Setup

1. Create a Discord application and bot at https://discord.com/developers/applications.
2. The bot uses slash commands for task management and reads ordinary messages only in the configured translation channel allowlist.
3. Invite the bot with `bot` and `applications.commands` scopes and permissions to view channels, send messages, embed links, and read message history.
4. Copy `.env.example` to `.env` and fill in the values.
5. In Developer Portal → **Bot**, enable the privileged **Message Content Intent**. The bot needs this to read ordinary message text for automatic translation.
6. Set `DISCORD_GUILD_ID` to your server ID for immediate guild command registration. Set `TRANSLATION_CHANNEL_IDS` to only the channels where translation is enabled; an empty value disables automatic translation.
7. Install dependencies: `python -m pip install -r requirements.txt`.
8. Run: `python bot.py`.

Never commit `.env`, bot tokens, or API keys.

## Translation behavior

- Each member opts in with `/language` and selects Slovak (`sk`), Spanish (`es`), or English (`en`). `/language` → `Vypnúť preklady` removes their preference.
- In an allowlisted channel, the original message stays in the channel. The bot privately DMs each opted-in member only when the detected source language differs from that member's selected language. For example, an English message is sent in Slovak to Slovak-preferring members and in Spanish to Spanish-preferring members.
- A DM preference is stored per server and user in SQLite. Message text and translations are not stored. If a member blocks server DMs, the bot cannot deliver their translation.
- The bot ignores bot messages, DMs, slash commands, and text without letters. It translates text only, not attachments or images. Messages longer than 700 characters are skipped.
- Each eligible message is sent to the configured AI provider. Do not enable this in channels where members may post secrets, private data, or sensitive research. Tell members before enabling the feature. Provider-side processing follows the provider's terms.

`BOT_DISPLAY_NAME` controls the name shown in translation replies and bot activity. The Discord application's actual username and the server nickname are managed in the Discord Developer Portal/server settings; changing this environment variable does not rename the registered bot account.

## AI provider

Set `AI_BASE_URL`, `AI_API_KEY`, and `AI_MODEL` for an OpenAI-compatible provider. Free API quotas are limited and can change. If the AI provider is unavailable or rate-limited, task commands continue to work without AI.

Do not send confidential firmware, unpublished vulnerabilities, private member data, credentials, or exploit details to a free-tier provider unless the project has reviewed that provider's data terms and approved the disclosure.

## Oracle Cloud

Use an Always Free eligible instance in your tenancy's home region. Oracle currently documents up to 2 Ampere A1 OCPUs and 12 GB RAM in the Always Free allowance; capacity is not guaranteed. Keep the instance within Always Free limits and set budget/usage alerts. Oracle may reclaim idle instances under its published policy.

For production, run the bot under systemd and keep the SQLite database on persistent block storage. Back up the database regularly.

## Status

The bot must be restarted with the updated code. Members then use `/language` to opt in and choose their language. The registered bot username is managed in the Discord Developer Portal. No personalized translation outcome has been validated across multiple Discord accounts.
