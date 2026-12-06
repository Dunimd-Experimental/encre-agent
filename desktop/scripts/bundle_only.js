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
 * Bundle-only build: runs the main/preload/renderer esbuild steps from
 * build.js, skipping the native-extension sync step (which fails with EBUSY
 * while the app is running).
 */
const path = require("path");
const fs = require("fs");
const esbuild = require("esbuild");
const desktop = __dirname;
const buildLocales = ["zh", "en", "zh-Hant", "ja", "ko", "de", "es", "pt", "tr", "ar", "he"];
esbuild.buildSync({ entryPoints: [path.join(desktop, "main.ts")], bundle: true, platform: "node", target: "node20", outfile: path.join(desktop, "dist", "main.js"), external: ["electron", "node-pty", "ws"] });
console.log("main.js bundled");
esbuild.buildSync({ entryPoints: [path.join(desktop, "preload.ts")], bundle: true, platform: "node", target: "node20", outfile: path.join(desktop, "dist", "preload.js"), external: ["electron"] });
console.log("preload.js bundled");
const chunksDir = path.join(desktop, "renderer", "chunks");
if (fs.existsSync(chunksDir)) fs.rmSync(chunksDir, { recursive: true, force: true });
esbuild.buildSync({ entryPoints: [path.join(desktop, "renderer", "src", "app.ts")], bundle: true, platform: "browser", target: "es2022", outdir: path.join(desktop, "renderer"), entryNames: "bundle", chunkNames: "chunks/[name]-[hash]", jsx: "automatic", jsxImportSource: "react", format: "esm", splitting: true, minify: true, legalComments: "inline", define: { BUILD_LOCALES_LIST: JSON.stringify(buildLocales) } });
console.log("renderer bundle rebuilt");
