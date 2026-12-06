# WeChat Auto Reply

Semi-automatically replies to WeChat contact messages — OCR the chat history, decide the reply, and send it when confident.

## What it does

A WeChat desktop automation skill that reads recent chat history and prepares a reply:

- **OCR the chat history** to see the latest messages from the selected contact.
- **Decide the reply** from that context.
- **Auto-send** when confidence is high (>85%); otherwise it presents a confirmation dialog before sending.
- **Proactive send** without OCR when the user just wants to send a message.

## How to use

Trigger it on "reply to this WeChat contact" or "send this message to a WeChat contact". The one-line Homebrew install auto-installs `cliclick`, `python@3`, and `pyobjc`, creates the global `wechat-auto-reply` command, and sets the skill link at `~/.Encre/workspace/skills/wechat-auto-reply` — no manual configuration.

## Configuration

None required; the install script sets everything up.

## Requirements

Bundled with Encre Agent; requires macOS (Homebrew) for the cliclick/pyobjc automation stack.
