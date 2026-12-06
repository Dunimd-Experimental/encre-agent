# Archive

Compress and unpack files — like the zip/tar programs, but built into Encre Agent.

## What it does

Lets the agent pack a folder into a single archive file, unpack an archive back into a folder, and peek inside one without unpacking:

- **Pack (create)** — turn chosen files or whole folders into a `.zip`, `.tar`, `.tar.gz`, `.tar.bz2` or `.tar.xz` file. Missing parent folders are created automatically. A `level` knob trades speed against file size (1 = fastest, 9 = smallest, 6 = balanced default).
- **Unpack (extract)** — restore everything into a folder you choose (next to the archive by default). The format is detected automatically, so archives unpack correctly even with a wrong file extension. Archives made on Windows unpack fine on macOS and Linux too.
- **Look inside (list)** — show what's in the archive (file names, sizes, dates) without unpacking anything.
- **Details (info)** — show the archive's overall facts: size, number of items, format.

While packing or unpacking, the chat shows live progress (e.g. `55%`) next to the archive's name.

## How it's used

You just ask the agent in plain language: "把 downloads 文件夹打包成 zip" or "unpack this archive into the temp folder". The agent then calls this tool for you. For archives you didn't create yourself, the agent should peek inside first (`list`) before unpacking — that's the safe habit.

## Permissions

The tool asks for two permissions:

- **Read files** — to read the files it packs into an archive.
- **Write files** — to create the archive and to unpack files onto disk.

## Requirements

Nothing to install. It works on Windows, macOS and Linux using only what's already built into Python.
