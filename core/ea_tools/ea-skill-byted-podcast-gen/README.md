# Byted Podcast Gen

Synthesizes summaries of topics or web-page content into podcast audio using the Volcengine Doubao voice podcast synthesis protocol.

## What it does

Turns a topic or a web page into a finished podcast audio clip. It follows the Doubao voice podcast synthesis protocol: the bundled script accepts the input topic or URL, generates the podcast script, synthesizes it with the configured voices, and returns the final audio. Mandatory rules (highest priority) cover input validation and error handling; the return value and error-handling behavior are documented in the skill's reference.

## How to use

Trigger it when the user wants a podcast audio summary of a topic or web-page content. Provide the topic or URL, let the script generate the script and audio, and return the resulting audio file path.

## Configuration

Requires the Doubao (Volcengine) voice-podcast credentials/environment variables documented in the skill.

## Requirements

Bundled with Encre Agent; requires Volcengine Doubao credentials.
