/**
 * Copyright © 2025-2026 Wenze Wei. All Rights Reserved.
 *
 * This file is part of Encre Agent.
 * The Encre Agent project belongs to the Dunimd Team.
 *
 * Licensed under the Apache License, Version 2.0 (the "License");
 * You may not use this file except in compliance with the License.
 * You may obtain a copy of the License at
 *
 *     http://www.apache.org/licenses/LICENSE-2.0
 *
 * Unless required by applicable law or agreed to in writing, software
 * distributed under the License is distributed on an "AS IS" BASIS,
 * WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
 * See the License for the specific language governing permissions and
 * limitations under the License.
 *
 * DISCLAIMER: Users must comply with applicable AI regulations.
 * Non-compliance may result in service termination or legal liability.
 */

/**
 * Rebuild and reinstall the two Python distributions the product ships with.
 *
 * `npm start` runs the unpackaged desktop against the in-repo Python source,
 * but the environment also holds published `encre-harness` and `encre-agent`
 * wheels. Without this step those installed distributions still carry the code
 * from the last manual install while the source tree has moved on.
 *
 * Flow: build both wheels from source (Rust is handled by build.js), then
 * force-reinstall them together so pip resolves the local `encre-agent ->
 * encre-harness` dependency. Builds run without isolation and without
 * dependency resolution so the step works offline.
 *
 * Invoked automatically by the package.json `prestart` hook; can also be run
 * directly with `npm run sync:python`.
 */

const { spawnSync } = require("child_process");
const fs = require("fs");
const path = require("path");

const repoRoot = path.resolve(__dirname, "..", "..");
const wheelDir = path.join(repoRoot, "tmp", "wheels");
const python = process.env.PYTHON || (process.platform === "win32" ? "python" : "python3");

/**
 * Log a prefixed error and terminate the script.
 *
 * @param {string} message - Human-readable failure description.
 * @returns {never}
 */
function fail(message) {
  console.error(`[python-sync] ${message}`);
  process.exit(1);
}

/**
 * Run a Python subcommand from the repo root, streaming its output.
 *
 * @param {string[]} args - Arguments passed after the interpreter, e.g.
 *   `["-m", "pip", "wheel"]`.
 * @param {string} [hint] - Optional troubleshooting note printed before the
 *   script exits when the command fails.
 * @returns {void}
 */
function run(args, hint) {
  const result = spawnSync(python, args, { cwd: repoRoot, stdio: "inherit" });
  if (result.error) {
    fail(`failed to run ${python}: ${result.error.message}`);
  }
  if (result.status !== 0) {
    if (hint) {
      console.error(`[python-sync] ${hint}`);
    }
    fail(`command failed (${result.status}): ${python} ${args.join(" ")}`);
  }
}

/**
 * Resolve the newest wheel on disk for a given distribution prefix.
 *
 * @param {string} prefix - Wheel filename prefix, e.g. `encre_harness-`.
 * @returns {string} Absolute path of the newest matching `.whl` file.
 * @throws {Error} Terminates the script if no wheel was produced.
 */
function wheelFor(prefix) {
  const matches = fs
    .readdirSync(wheelDir)
    .filter((name) => name.startsWith(prefix) && name.endsWith(".whl"))
    .sort();
  if (matches.length === 0) {
    fail(`no wheel produced for ${prefix} in ${wheelDir}`);
  }
  return path.join(wheelDir, matches[matches.length - 1]);
}

/**
 * Build both wheels from source and force-install them into the current
 * environment.
 *
 * @returns {void}
 */
function main() {
  fs.mkdirSync(wheelDir, { recursive: true });

  // Remove leftover wheels so the file picked below is always this build.
  for (const name of fs.readdirSync(wheelDir)) {
    if (name.startsWith("encre_harness-") || name.startsWith("encre_agent-")) {
      fs.rmSync(path.join(wheelDir, name), { force: true });
    }
  }

  console.log("[python-sync] building encre-harness");
  run(["-m", "pip", "wheel", "--no-deps", "--no-build-isolation", "-w", wheelDir, "./harness"]);

  console.log("[python-sync] building encre-agent");
  run(["-m", "pip", "wheel", "--no-deps", "--no-build-isolation", "-w", wheelDir, "./core"]);

  const harnessWheel = wheelFor("encre_harness-");
  const agentWheel = wheelFor("encre_agent-");

  console.log("[python-sync] installing encre-harness + encre-agent");
  run(
    [
      "-m",
      "pip",
      "install",
      "--no-deps",
      "--force-reinstall",
      harnessWheel,
      agentWheel,
    ],
    "close any running Encre Agent instance and retry: Windows locks encre/_native.pyd while the app is open",
  );

  console.log("[python-sync] done");
}

main();
