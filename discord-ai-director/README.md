# Translator Bot — Project Zero

A self-hosted Discord bot that posts a public translation card for each text message in explicitly enabled channels. Each card includes the original and Slovak, Spanish, and English versions, so everyone in that shared channel can read their language. It also retains the Project Zero task-management slash commands.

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

The bot is an assistant, not an autonomous authority. It must not close research tasks as verified, publish findings, change priorities, or assign members without explicit approval from an authorized human.

## Setup

1. Create a Discord application and bot at https://discord.com/developers/applications.
2. The bot uses slash commands for task management and, when configured, reads ordinary messages only in the translation channel allowlist.
3. Invite the bot with `bot` and `applications.commands` scopes and permissions to view channels, send messages, embed links, and read message history.
4. Copy `.env.example` to `.env` and fill in the values.
5. In Developer Portal → **Bot**, enable the privileged **Message Content Intent**. The bot needs this to read ordinary message text for automatic translation.
6. Configure `TRANSLATION_CHANNEL_IDS` with only the channel IDs where members expect translation. An empty value disables automatic translation.
7. Install dependencies: `python -m pip install -r requirements.txt`.
8. Run: `python bot.py`.

Never commit `.env`, bot tokens, or API keys.

## Translation behavior

- In an allowlisted server channel, a message up to 700 characters is translated into all three supported languages: Slovak (`sk`), Spanish (`es`), and English (`en`). The bot replies with one embed containing the original and all three language versions.
- Translations are public to everyone in that channel. Discord cannot show a different version of one ordinary channel message to each member. This mode intentionally posts all language versions instead of private per-user translations.
- The bot ignores its own messages, DMs, slash-command messages, and text without letters. It currently translates text only; it does not inspect attachments or images.
- The translation provider is stateless for each message. Translation text is not written to the bot's SQLite database. Provider-side processing and retention follow the provider's terms.
- The AI provider must be configured with `AI_BASE_URL`, `AI_API_KEY`, and `AI_MODEL`. If it is unavailable, the original message remains unchanged and the bot reports that translation failed.
- Do not enable translation in channels where members may post secrets, private data, or sensitive research. Every eligible message is sent to the configured AI provider for translation. Tell members before enabling the feature.

`BOT_DISPLAY_NAME` controls the name shown in translation replies and bot activity. The Discord application's actual username and the server nickname are managed in the Discord Developer Portal/server settings; changing this environment variable does not rename the registered bot account.

## AI provider

Set `AI_BASE_URL`, `AI_API_KEY`, and `AI_MODEL` for an OpenAI-compatible provider. Free API quotas are limited and can change. If the AI provider is unavailable or rate-limited, task commands continue to work without AI.

Do not send confidential firmware, unpublished vulnerabilities, private member data, credentials, or exploit details to a free-tier provider unless the project has reviewed that provider's data terms and approved the disclosure.

## Oracle Cloud

Use an Always Free eligible instance in your tenancy's home region. Oracle currently documents up to 2 Ampere A1 OCPUs and 12 GB RAM in the Always Free allowance; capacity is not guaranteed. Keep the instance within Always Free limits and set budget/usage alerts. Oracle may reclaim idle instances under its published policy.

For production, run the bot under systemd and keep the SQLite database on persistent block storage. Back up the database regularly.

## Status

The translation code is prepared, but this repository does not contain a Discord token and the bot has not been connected to or deployed on the server. Enable the Message Content Intent, set a channel allowlist, configure the provider, and change the registered bot username in the Discord Developer Portal before live use. No real Discord messages were processed during development.
