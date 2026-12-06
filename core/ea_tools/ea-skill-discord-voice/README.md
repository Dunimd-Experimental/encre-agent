# Discord Voice

Connects Encre Agent to a Discord voice channel to speak and listen.

## What it does

A Discord Voice bot integration. It covers the feature set, the requirements to run it (a Discord bot token, a voice-capable bot, and the audio stack), and the installation/config steps.

- Join and leave voice channels.
- Play synthesized/streamed audio into the channel.
- Receive and react to voice activity where supported.

## How to use

Trigger when the user wants the agent to join a Discord voice channel or speak there. Follow the installation and configuration steps to set up the bot, then the agent can join and talk.

## Configuration

Requires a `DISCORD_BOT_TOKEN` for a voice-enabled bot, plus `discord.py` and `PyNaCl`.

## Requirements

Bundled with Encre Agent; requires `discord.py>=2.3` and `PyNaCl>=1.5` for voice support.
