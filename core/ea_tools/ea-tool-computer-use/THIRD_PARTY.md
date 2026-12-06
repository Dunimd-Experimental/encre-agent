# Third-party notices — `ea-tool-computer-use`

This plugin ships **compiled artifacts** of a third-party project. It does not
vendor that project's source code: GitHub Actions checks out the pinned tag at
build time, compiles one binary per platform, and injects the result into the
wheel under `ea_tool_computer_use/_vendor/<platform-key>/`.

## agent-desktop

| | |
|---|---|
| Project | agent-desktop |
| Upstream | https://github.com/vercel-labs/agent-desktop |
| Owner | Vercel Labs |
| Version | `v1.3.1` |
| License | Apache License 2.0 (full text: [`LICENSE.agent-desktop`](LICENSE.agent-desktop)) |
| Shipped form | Compiled CLI executable per platform/arch (see `_vendor/artifacts.json`) |
| Modifications | **None.** The upstream source is compiled unmodified. |

### What we redistribute

| Artifact | Platforms |
|---|---|
| `agent-desktop` (`agent-desktop.exe` on Windows) | win32-x64, win32-arm64, darwin-x64, darwin-arm64, linux-x64, linux-arm64 |
| `agent-desktop-macos-helper` | darwin-x64, darwin-arm64 |
| `agent-desktop-linux-clipboard-owner` | linux-x64, linux-arm64 |

### Compliance

Apache-2.0 §4 obliges redistributors to:

1. give recipients a copy of the License — shipped as `LICENSE.agent-desktop`
   and included in every wheel built by the CI workflow;
2. retain copyright, patent, trademark and attribution notices — the upstream
   source carries them unmodified, and the table above names the project,
   owner and version;
3. state significant modifications — there are none;
4. include any upstream `NOTICE` file — upstream v1.3.1 publishes **no**
   `NOTICE` file, so there is nothing to aggregate.

Apache-2.0 §6 grants **no trademark licence**. Encre Agent may state that it
*contains* agent-desktop, but must not use the project's name or marks as its
own, nor imply endorsement by Vercel Labs.

### Why binaries are built rather than downloaded

The build runs from source so the artifact set is reproducible from a pinned
commit and does not depend on any third-party mirror staying online. The
`_vendor/artifacts.json` index records the commit and the SHA-256 of every
shipped file; the runtime verifies that index before the executable is ever
run (see `ea_tool_computer_use/_binary/installer.py`).
