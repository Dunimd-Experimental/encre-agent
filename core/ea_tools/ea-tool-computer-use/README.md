# Computer

Desktop control for Encre Agent, driven by the OS accessibility tree.

## What it does

The plugin contributes one tool, `computer`, that operates native applications
on Windows, macOS and Linux. It reads the accessibility tree through
UI Automation / AX / AT-SPI and returns a compact digest of actionable
elements, each with a `ref` such as `@s8f3k2p9:e5`. The model acts on a ref and
then observes again to verify.

There is no OCR, no pixel matching and no vision requirement. Browser pages are
handled by the separate `browser` tool; this plugin is desktop-only.

## How to use

```
observe(app="notepad.exe")    → refs
click(ref="@s8f3k2p9:e5")
observe(app="notepad.exe")    → verify
```

`observe` defaults to a skeleton, interactive-only, compact walk because dense
Electron applications exceed the engine's observation deadline on a full tree.
Drill into a container with `root`.

Physical input (pointer moves, focus changes) is opt-in per call through
`headed=true`; the default is headless semantic delivery that never disturbs
the user's desktop.

## Engine

The tool drives a compiled `agent-desktop` CLI (Vercel Labs, Apache-2.0). This
plugin does not vendor its source:

- `_vendor/<platform>/` holds the compiled binaries and an `artifacts.json`
  SHA-256 index, both produced by
  [.github/workflows/computer-use-binaries.yml](.github/workflows/computer-use-binaries.yml)
  from the tag pinned in [ea_tool_computer_use/_binary/manifest.py](ea_tool_computer_use/_binary/manifest.py).
- On first use the binaries are verified against that index, copied into
  `<data root>/tools/agent-desktop/<version>/<platform>/`, marked executable
  and activated atomically. Wheels cannot carry the POSIX executable bit, so
  this step is mandatory, not an optimisation.
- `ENCRE_COMPUTER_BINARY` overrides the whole mechanism for local development;
  `ENCRE_DATA_DIR` relocates the install root.

Licensing and attribution: [THIRD_PARTY.md](THIRD_PARTY.md).

## Requirements

- Windows 10 1809+ (UIA, no extra permission)
- macOS 13+ (AX; one-time Accessibility grant, reported by `status`)
- Ubuntu 24.04+ (AT-SPI, X11 or Wayland)

`status` reports the permission state and the resolved engine path before the
first action runs.
