# Project Zero — AI Project Director

A self-hosted Discord research coordinator. The first version focuses on task tracking and controlled AI assistance.

## Architecture

- Python 3.12+
- discord.py 2.x (slash commands)
- SQLite for tasks and audit history
- OpenAI-compatible free-tier inference API (provider configurable)
- Oracle Cloud Infrastructure Always Free VM for hosting

## Current MVP commands

- `/tasks` — list open tasks
- `/task_add` — add a task (director/admin only)
- `/claim` — claim a task
- `/done` — submit a task for review (does not mark it verified)
- `/ask` — ask the AI assistant

The bot is an assistant, not an autonomous authority. It must not close research tasks as verified, publish findings, change priorities, or assign members without explicit approval from an authorized human.

## Setup

1. Create a Discord application and bot at https://discord.com/developers/applications.
2. Enable the **Message Content** intent only if you later add free-form message listening. The MVP uses slash commands.
3. Invite the bot with `bot` and `applications.commands` scopes and permissions to view/send messages.
4. Copy `.env.example` to `.env` and fill in the values.
5. Install dependencies: `python -m pip install -r requirements.txt`.
6. Run: `python bot.py`.

Never commit `.env`, bot tokens, or API keys.

## AI provider

Set `AI_BASE_URL`, `AI_API_KEY`, and `AI_MODEL` for an OpenAI-compatible provider. Free API quotas are limited and can change. If the AI provider is unavailable or rate-limited, task commands continue to work without AI.

Do not send confidential firmware, unpublished vulnerabilities, private member data, credentials, or exploit details to a free-tier provider unless the project has reviewed that provider's data terms and approved the disclosure.

## Oracle Cloud

Use an Always Free eligible instance in your tenancy's home region. Oracle currently documents up to 2 Ampere A1 OCPUs and 12 GB RAM in the Always Free allowance; capacity is not guaranteed. Keep the instance within Always Free limits and set budget/usage alerts. Oracle may reclaim idle instances under its published policy.

For production, run the bot under systemd and keep the SQLite database on persistent block storage. Back up the database regularly.

## Status

Starter scaffold only. Not yet deployed, not connected to the Discord server, and not authorized to perform moderation or autonomous task assignment.
