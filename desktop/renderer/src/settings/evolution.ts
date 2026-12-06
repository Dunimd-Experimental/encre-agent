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
 * Eok panel: the unified home of the Eok governor card, self-evolution
 * settings (growth, autonomy, designated-model, dream, directives),
 * environment awareness toggles and the two graph editors (evolution and
 * memory).  Every control merge-writes through the backend's admin endpoint
 * (`/evolution/config`); the evolution-graph editor is a timeline SVG of the
 * memory corpus's supersede lineages fed from `/evolution/tree`, while the
 * memory graph editor opens the unchanged relationship-graph control.
 *
 * Every exported function receives the settings panel instance as `this`
 * and reads its evolution state (`_evolutionConfig`) and shared helpers
 * (dropdown rendering, escaping) from it.
 */
import { t } from "../features/i18n.js";
import { isDemoMode, demoModelName, demoItemName } from "../features/demo_mode.js";
import { renderEokCard, loadEokStatus } from "../features/eok/eok.js";
import { subscribe, getState } from "../core/state.js";
import type { DropdownOption } from "../ui/dropdown.js";
import { lucideIcon, settingsCard, settingsItemDivider, settingsItemInfo, settingsItemRow, settingsItemControl } from "../ui/primitives.js";

/** Build a normalised 0..1 sparkline for one learning-curve series. */
function _growthSeries(values: number[], color: string): string {
  const width = 280;
  const height = 54;
  const pad = 4;
  if (values.length === 0) return "";
  const count = values.length;
  const step = count > 1 ? (width - pad * 2) / (count - 1) : 0;
  const toY = (value: number): number =>
    height - pad - Math.max(0, Math.min(1, value)) * (height - pad * 2);
  const points = values.map((value, index) => `${(pad + index * step).toFixed(1)},${toY(value).toFixed(1)}`);
  const line = `M ${points.join(" L ")}`;
  const area = `${line} L ${(pad + (count - 1) * step).toFixed(1)},${height - pad} L ${pad},${height - pad} Z`;
  const lastX = pad + (count - 1) * step;
  return `<svg width="100%" height="${height}" viewBox="0 0 ${width} ${height}" preserveAspectRatio="none" style="display:block;overflow:visible">
    <path d="${area}" fill="${color}" opacity=".10"/>
    <path d="${line}" fill="none" stroke="${color}" stroke-width="1.6" stroke-linejoin="round" stroke-linecap="round"/>
    <circle cx="${lastX.toFixed(1)}" cy="${toY(values[count - 1]).toFixed(1)}" r="2.4" fill="${color}"/>
  </svg>`;
}

/** One labelled series with its latest value and first-vs-last delta. */
function _growthBlock(label: string, hint: string, values: number[], color: string, goodWhenDown: boolean): string {
  if (values.length === 0) return "";
  const latest = values[values.length - 1];
  const delta = values.length > 1 ? (latest - values[0]) * 100 : 0;
  const improving = goodWhenDown ? delta < 0 : delta > 0;
  const arrow = delta === 0 ? "→" : delta > 0 ? "↑" : "↓";
  const deltaColor = delta === 0 ? "var(--text-muted)" : improving ? "var(--success)" : "var(--error)";
  return `<div style="margin-bottom:var(--space-3)">
    <div style="display:flex;justify-content:space-between;align-items:baseline;gap:8px;margin-bottom:4px">
      <span style="font-weight:560">${label}</span>
      <span style="font-size:11.5px;color:var(--text-muted)">${hint}</span>
    </div>
    <div style="display:flex;align-items:center;gap:10px">
      <div style="flex:1 1 auto;min-width:0">${_growthSeries(values, color)}</div>
      <div style="flex:0 0 72px;text-align:right">
        <div style="font-weight:600">${(latest * 100).toFixed(1)}%</div>
        <div style="font-size:11px;color:${deltaColor}">${arrow} ${Math.abs(delta).toFixed(1)}pt</div>
      </div>
    </div>
  </div>`;
}

/** The evidence ledger: what moved belief versus what was merely recalled.

 * These are the only counters that can change confidence, so they answer the
 * question the curves cannot: "is the agent right more often than it is
 * simply confident?"  A high retrieval count against a low confirmation rate
 * is the noise-to-belief leak made visible.
 */
function _evidenceBlock(graph: any): string {
  const confirmed = Number(graph?.confirmations) || 0;
  const contradicted = Number(graph?.contradictions) || 0;
  const retrieved = Number(graph?.retrieval_hits) || 0;
  const outcomes = confirmed + contradicted;
  if (outcomes === 0 && retrieved === 0) return "";
  const rate = outcomes > 0 ? confirmed / outcomes : 0;
  const rateColor = outcomes === 0 ? "var(--text-muted)" : rate >= 0.8 ? "var(--success)" : rate >= 0.5 ? "var(--warning)" : "var(--error)";
  const row = (label: string, value: string, color?: string): string =>
    `<div style="display:flex;justify-content:space-between;gap:8px;padding:2px 0">
      <span style="font-size:12px;color:var(--text-muted)">${label}</span>
      <span style="font-size:12px;font-weight:600${color ? `;color:${color}` : ""}">${value}</span>
    </div>`;
  return `<div style="margin-bottom:var(--space-3)">
    <div style="display:flex;justify-content:space-between;align-items:baseline;gap:8px;margin-bottom:4px">
      <span style="font-weight:560">${t("settings.evolutionEvidence")}</span>
      <span style="font-size:11.5px;color:var(--text-muted)">${t("settings.evolutionEvidenceDesc")}</span>
    </div>
    ${row(t("settings.evolutionEvidenceConfirmed"), String(confirmed), "var(--success)")}
    ${row(t("settings.evolutionEvidenceContradicted"), String(contradicted), contradicted > 0 ? "var(--error)" : undefined)}
    ${row(t("settings.evolutionEvidenceRetrieved"), String(retrieved))}
    ${row(t("settings.evolutionEvidenceRate"), outcomes === 0 ? "—" : `${Math.round(rate * 100)}%`, rateColor)}
  </div>`;
}

export function renderEokPanelImpl(this: any): void {
    const panel = this.panels.memory as HTMLElement;
    const hourOptions: DropdownOption[] = Array.from({ length: 24 }, (_, h) => ({
      id: String(h),
      label: `${String(h).padStart(2, "0")}:00`,
    }));
    const budgetOptions: DropdownOption[] = Array.from({ length: 13 }, (_, n) => ({
      id: String(n),
      label: String(n),
    }));
    // Designated-model options: every enabled model plus "follow session"
    // (empty value = the backend falls back to the conversation's model).
    const followOption: DropdownOption = { id: "", label: t("settings.followSessionModel") };
    const modelOptions: DropdownOption[] = [
      followOption,
      ...(getState().modelConfigs || [])
        .filter((m: any) => m.enabled !== false)
        .map((m: any) => ({ id: String(m.model_id ?? m.name ?? ""), label: isDemoMode() ? demoModelName(m.model_id) : String(m.name || m.model_id || "") })),
    ];
    const cfg = this._evolutionConfig;

    panel.innerHTML = `
      <div class="settings-section-title"><img class="section-title-icon" src="assets/Encre.ico" alt="" /> ${t("settings.eok")}</div>
      ${settingsCard()}
        <div style="padding:10px 12px 12px">
          <div style="display:flex;align-items:baseline;justify-content:space-between;gap:10px;margin-bottom:8px">
            <div class="settings-item-title" style="margin:0">${t("settings.evolutionGrowth")}</div>
            <span style="font-size:11.5px;color:var(--text-muted);text-align:right">${t("settings.evolutionGrowthDesc")}</span>
          </div>
          <div id="evo-growth-body" style="font-size:12px;color:var(--text-muted)">${t("settings.evolutionGrowthEmpty")}</div>
        </div>
      </div>
      ${settingsCard()}
        ${settingsItemRow(settingsItemInfo(`${t("settings.evolutionAutonomy")}`, `${t("settings.evolutionAutonomyDesc")}`), `
          ${settingsItemControl()}
            <label class="toggle-switch">
              <input type="checkbox" id="evo-autonomy-enabled" ${cfg.autonomy_enabled === false ? "" : "checked"} />
              <span class="toggle-slider"></span>
            </label>
          </div>`)}
        ${settingsItemDivider()}
        ${settingsItemRow(settingsItemInfo(`${t("settings.evolutionAutonomyBudget")}`, `${t("settings.evolutionAutonomyBudgetDesc")}`), `
          ${settingsItemControl()}
            <div class="model-form-dropdown-row">
              ${this.renderDropdown("evo-autonomy-budget-dd", budgetOptions, String(cfg.autonomy_daily_budget ?? 6), () => {})}
            </div>
          </div>`)}
        ${settingsItemDivider()}
        ${settingsItemRow(settingsItemInfo(`${t("settings.evolutionAutonomyQuiet")}`, `${t("settings.evolutionAutonomyQuietDesc")}`), `
          ${settingsItemControl()}
            <div class="model-form-dropdown-row" style="display:flex;align-items:center">
              ${this.renderDropdown("evo-autonomy-quiet-start-dd", hourOptions, String(cfg.autonomy_quiet_start ?? 0), () => {})}
              <span style="margin:0 6px;color:var(--text-muted)">–</span>
              ${this.renderDropdown("evo-autonomy-quiet-end-dd", hourOptions, String(cfg.autonomy_quiet_end ?? 7), () => {})}
            </div>
          </div>`)}
        ${settingsItemDivider()}
        ${settingsItemRow(settingsItemInfo(`${t("settings.evolutionModel")}`, `${t("settings.evolutionModelDesc")}`), `
          ${settingsItemControl()}
            <div class="model-form-dropdown-row">
              ${this.renderDropdown("evo-evolution-model-dd", modelOptions, String(cfg.evolution_model ?? ""), () => {})}
            </div>
          </div>`)}
        ${settingsItemDivider()}
        ${settingsItemRow(settingsItemInfo(`${t("settings.evolutionLonghaulModel")}`, `${t("settings.evolutionLonghaulModelDesc")}`), `
          ${settingsItemControl()}
            <div class="model-form-dropdown-row">
              ${this.renderDropdown("evo-longhaul-model-dd", modelOptions, String(cfg.evolution_longhaul_model ?? ""), () => {})}
            </div>
          </div>`)}
      </div>
      ${settingsCard()}
        ${settingsItemRow(settingsItemInfo(`${t("settings.evolutionDream")}`, `${t("settings.evolutionDreamDesc")}`), `
          ${settingsItemControl()}
            <label class="toggle-switch">
              <input type="checkbox" id="evo-dream-enabled" ${cfg.dream_enabled ? "checked" : ""} />
              <span class="toggle-slider"></span>
            </label>
          </div>`)}
        ${settingsItemDivider()}
        ${settingsItemRow(settingsItemInfo(`${t("settings.evolutionDreamHour")}`, `${t("settings.evolutionDreamHourDesc")}`), `
          ${settingsItemControl()}
            <div class="model-form-dropdown-row">
              ${this.renderDropdown("evo-dream-hour-dd", hourOptions, String(cfg.dream_hour ?? 0), () => {})}
            </div>
          </div>`)}
        ${settingsItemDivider()}
        ${settingsItemRow(settingsItemInfo(`${t("settings.evolutionEnvApp")}`, `${t("settings.evolutionEnvAppDesc")}`), `
          ${settingsItemControl()}
            <label class="toggle-switch">
              <input type="checkbox" id="evo-env-app" ${cfg.env_app_scan ? "checked" : ""} />
              <span class="toggle-slider"></span>
            </label>
          </div>`)}
        ${settingsItemDivider()}
        ${settingsItemRow(settingsItemInfo(`${t("settings.evolutionEnvFile")}`, `${t("settings.evolutionEnvFileDesc")}`), `
          ${settingsItemControl()}
            <label class="toggle-switch">
              <input type="checkbox" id="evo-env-file" ${cfg.env_file_scan ? "checked" : ""} />
              <span class="toggle-slider"></span>
            </label>
          </div>`)}
      </div>
      ${settingsCard()}
        ${settingsItemRow(settingsItemInfo(`${t("settings.evolutionDirectives")}`, `${t("settings.evolutionDirectivesDesc")}`), `
          ${settingsItemControl()}
            <button class="btn-icon" id="evo-directives-open" data-tooltip="${t("settings.evolutionDirectives")}">${lucideIcon("arrow-up-right")}</button>
          </div>`)}
      </div>
      ${settingsCard()}
        ${settingsItemRow(settingsItemInfo(`${t("settings.evolutionGraph")}`, `${t("settings.evolutionGraphDesc")}`), `
          ${settingsItemControl()}
            <button class="btn-icon" id="evo-evograph-open" data-tooltip="${t("settings.evolutionGraph")}">${lucideIcon("arrow-up-right")}</button>
          </div>`)}
      </div>
      ${settingsCard()}
        ${settingsItemRow(settingsItemInfo(`${t("settings.memoryGraph")}`, `${t("settings.memoryGraphDesc")}`), `
          ${settingsItemControl()}
            <button class="btn-icon" id="evo-graph-open" data-tooltip="${t("settings.memoryGraph")}">${lucideIcon("arrow-up-right")}</button>
          </div>`)}
      </div>
      <div class="settings-section-title">${lucideIcon("sparkles", "lucide section-title-icon")} ${t("eok.statusTitle")}</div>
      ${settingsCard()}
        <div id="eok-card-host" style="padding:10px 12px 12px"></div>
      </div>`;
    if (typeof (window as any).lucide !== "undefined") {
      (window as any).lucide.createIcons({ root: panel });
    }

    const eokHost = panel.querySelector("#eok-card-host") as HTMLElement | null;
    if (eokHost) renderEokCard(eokHost);
    panel.querySelector("#evo-graph-open")?.addEventListener("click", () => this._openMemoryEditor());
    panel.querySelector("#evo-evograph-open")?.addEventListener("click", () => this._openEvolutionEditor());
    panel.querySelector("#evo-directives-open")?.addEventListener("click", () => this._openDirectivesEditor());

    const bindToggle = (id: string, key: string) => {
      panel.querySelector(`#${id}`)?.addEventListener("change", (e) => {
        const on = (e.target as HTMLInputElement).checked;
        this._evolutionConfig[key] = on;
        this._saveEvolutionConfig(key, on);
      });
    };
    bindToggle("evo-dream-enabled", "dream_enabled");
    bindToggle("evo-env-app", "env_app_scan");
    bindToggle("evo-env-file", "env_file_scan");
    bindToggle("evo-autonomy-enabled", "autonomy_enabled");

    this._loadEvolutionConfig(panel, hourOptions);
    void this._loadEvolutionGrowth(panel);
  }

/**
 * Paint the measured "gets better with use" surface from `/evolution/snapshot`.
 *
 * Two independent series, both read-only:
 * ``competence.curve`` -- per scored turn, the cumulative correction rate
 * (falling = fewer interventions needed); ``learning_eval`` -- per fixed-suite
 * round, the pass rate written by ``EvalRunner.run_curve``.  Empty series are
 * omitted, and a failed fetch degrades to the panel's unavailable message.
 */
export async function _loadEvolutionGrowthImpl(this: any, panel: HTMLElement): Promise<void> {
    const body = panel.querySelector("#evo-growth-body") as HTMLElement | null;
    if (!body) return;
    const unavailable = (): void => {
      body.innerHTML = `<div>${t("settings.evolutionSnapshotUnavailable")}</div>`;
    };
    try {
      const res = await window.electronAPI?.adminFetch("/evolution/snapshot");
      if (!res?.ok || !res.body) {
        unavailable();
        return;
      }
      const snap = JSON.parse(res.body);
      const curve = Array.isArray(snap?.competence?.curve) ? snap.competence.curve : [];
      const evalCurve = Array.isArray(snap?.learning_eval) ? snap.learning_eval : [];
      const effort = curve.map((point: any) => Number(point?.correction_rate) || 0);
      const passRate = evalCurve.map((point: any) => Number(point?.pass_rate) || 0);
      const blocks = [
        _evidenceBlock(snap?.graph),
        _growthBlock(
          t("settings.evolutionGrowthEffort"),
          `${effort.length} ${t("settings.evolutionGrowthTurns")}`,
          effort,
          "var(--warning)",
          true,
        ),
        _growthBlock(
          t("settings.evolutionGrowthPass"),
          `${passRate.length} ${t("settings.evolutionGrowthRounds")}`,
          passRate,
          "var(--success)",
          false,
        ),
      ].filter(Boolean);
      body.innerHTML = blocks.length > 0
        ? blocks.join("")
        : `<div>${t("settings.evolutionGrowthEmpty")}</div>`;
    } catch {
      unavailable();
    }
  }

/** Fetch the evolution config from the backend and reconcile the rows. */
export async function _loadEvolutionConfigImpl(this: any, panel: HTMLElement, hourOptions: DropdownOption[]): Promise<void> {
    const budgetOptions: DropdownOption[] = Array.from({ length: 13 }, (_, n) => ({
      id: String(n),
      label: String(n),
    }));
    try {
      const res = await window.electronAPI?.adminFetch("/evolution/config");
      if (!res?.ok || !res.body) return;
      const cfg = JSON.parse(res.body);
      if (!cfg || typeof cfg !== "object") return;
      this._evolutionConfig = { ...this._evolutionConfig, ...cfg };
      const dream = panel.querySelector("#evo-dream-enabled") as HTMLInputElement | null;
      if (dream) dream.checked = !!this._evolutionConfig.dream_enabled;
      const app = panel.querySelector("#evo-env-app") as HTMLInputElement | null;
      if (app) app.checked = !!this._evolutionConfig.env_app_scan;
      const file = panel.querySelector("#evo-env-file") as HTMLInputElement | null;
      if (file) file.checked = !!this._evolutionConfig.env_file_scan;
      const auto = panel.querySelector("#evo-autonomy-enabled") as HTMLInputElement | null;
      if (auto) auto.checked = this._evolutionConfig.autonomy_enabled !== false;
      // Re-point the autonomy dropdowns at the loaded values.
      const budgetWrap = panel.querySelector(`#evo-autonomy-budget-dd-wrap`);
      if (budgetWrap) {
        budgetWrap.outerHTML = this.renderDropdown(
          "evo-autonomy-budget-dd", budgetOptions,
          String(Math.max(0, Math.min(12, Number(this._evolutionConfig.autonomy_daily_budget ?? 6)))),
          () => {},
        );
      }
      const rePointHour = (id: string, value: number) => {
        const wrap = panel.querySelector(`#${id}-wrap`);
        if (wrap) {
          wrap.outerHTML = this.renderDropdown(
            id, hourOptions,
            String(Math.max(0, Math.min(23, Math.round(Number(value) || 0)))),
            () => {},
          );
        }
      };
      rePointHour("evo-autonomy-quiet-start-dd", Number(this._evolutionConfig.autonomy_quiet_start ?? 0));
      rePointHour("evo-autonomy-quiet-end-dd", Number(this._evolutionConfig.autonomy_quiet_end ?? 7));
      // Re-point the two designated-model dropdowns (same fresh-markup swap
      // as the hour rows; options rebuilt here because the panel may have
      // been rendered before the model list settled).
      const followOption: DropdownOption = { id: "", label: t("settings.followSessionModel") };
      const modelOptions: DropdownOption[] = [
        followOption,
        ...(getState().modelConfigs || [])
          .filter((m: any) => m.enabled !== false)
          .map((m: any) => ({ id: String(m.model_id ?? m.name ?? ""), label: isDemoMode() ? demoModelName(m.model_id) : String(m.name || m.model_id || "") })),
      ];
      const rePointModel = (id: string, value: string) => {
        const wrap = panel.querySelector(`#${id}-wrap`);
        const current = modelOptions.some((o) => o.id === value) ? value : "";
        if (wrap) {
          wrap.outerHTML = this.renderDropdown(id, modelOptions, current, () => {});
        }
      };
      rePointModel("evo-evolution-model-dd", String(this._evolutionConfig.evolution_model ?? ""));
      rePointModel("evo-longhaul-model-dd", String(this._evolutionConfig.evolution_longhaul_model ?? ""));
      // Re-point the hour dropdown at the loaded value. renderDropdown emits
      // fresh markup for the whole wrap (the only node carrying stable ids),
      // so swap it in place and re-run the icon pass.
      const hourWrap = panel.querySelector(`#evo-dream-hour-dd-wrap`);
      if (hourWrap) {
        hourWrap.outerHTML = this.renderDropdown("evo-dream-hour-dd", hourOptions, String(this._evolutionConfig.dream_hour ?? 0), () => {});
      }
      if (typeof (window as any).lucide !== "undefined") {
        (window as any).lucide.createIcons({ root: panel });
      }
      this.bindDropdown("evo-dream-hour-dd", (val: string) => {
        const hour = Math.max(0, Math.min(23, Number(val) || 0));
        this._evolutionConfig.dream_hour = hour;
        this._saveEvolutionConfig("dream_hour", hour);
      });
      this.bindDropdown("evo-autonomy-budget-dd", (val: string) => {
        const budget = Math.max(0, Math.min(12, Number(val) || 0));
        this._evolutionConfig.autonomy_daily_budget = budget;
        this._saveEvolutionConfig("autonomy_daily_budget", budget);
      });
      this.bindDropdown("evo-autonomy-quiet-start-dd", (val: string) => {
        const hour = Math.max(0, Math.min(23, Number(val) || 0));
        this._evolutionConfig.autonomy_quiet_start = hour;
        this._saveEvolutionConfig("autonomy_quiet_start", hour);
      });
      this.bindDropdown("evo-autonomy-quiet-end-dd", (val: string) => {
        const hour = Math.max(0, Math.min(23, Number(val) || 0));
        this._evolutionConfig.autonomy_quiet_end = hour;
        this._saveEvolutionConfig("autonomy_quiet_end", hour);
      });
      this.bindDropdown("evo-evolution-model-dd", (val: string) => {
        this._evolutionConfig.evolution_model = val;
        this._saveEvolutionConfig("evolution_model", val);
      });
      this.bindDropdown("evo-longhaul-model-dd", (val: string) => {
        this._evolutionConfig.evolution_longhaul_model = val;
        this._saveEvolutionConfig("evolution_longhaul_model", val);
      });
    } catch {
      // Backend unreachable: the default-rendered rows stay; the next panel
      // hop retries the load.  Toggling still writes through the endpoint.
    }
    // Prefetch the evolution tree so opening the graph card paints
    // instantly from the cache (the card refreshes in the background).
    try {
      const res = await window.electronAPI?.adminFetch("/evolution/tree");
      if (res?.ok && res.body) {
        const data = JSON.parse(res.body);
        if (data && typeof data === "object") this._evolutionTreeCache = data;
      }
    } catch {
      /* the graph card fetches on open when the prefetch failed */
    }
  }

/** Merge-write one evolution key through the admin endpoint. */
export function _saveEvolutionConfigImpl(this: any, key: string, value: unknown): void {
    const qs = `${encodeURIComponent(key)}=${encodeURIComponent(String(value))}`;
    void window.electronAPI?.adminFetch(`/evolution/config?${qs}`);
  }

/** The evolution-graph editor card: the memory corpus's evolution rendered
 * by the same relationship-graph control as the memory graph (radial
 * layout, draggable nodes, pan/zoom, unified hover popover) — supersede
 * lineage draws as the control's own "supersedes" relation styling,
 * autonomy origins reuse the dashed candidate ring. Fed from the cached
 * `/evolution/tree` payload (prefetched on panel load) so it paints
 * instantly; a node click opens the evolution-trace sub-page, the top-bar
 * arrow returns to the graph. Opened from the self-evolution panel's
 * evolution-graph row. */
export function _openEvolutionEditorImpl(this: any): void {
    // Same editor-card pattern as the memory graph: graph view + a trace
    // sub-page, one exit (top-bar back arrow), capture-phase routing.  No
    // fetch modal -- the card paints instantly from the cached tree
    // (prefetched when the settings panel loads) and refreshes in the
    // background through the control's structural-diff update.
    const bodyHtml = `<style>
      #evo-graph-host .evo-node { cursor: pointer; }
      #evo-graph-host .evo-node:hover .evo-dot { stroke: var(--text-primary,#fff); stroke-width: 1.6; }
      #evo-graph-host .evo-node.selected .evo-dot { stroke: var(--text-primary,#fff); stroke-width: 2; }
      #evo-trace-view .evo-chip { display:inline-block; padding:1px 8px; margin:2px 4px 2px 0; border-radius:999px; background:var(--border); font-size:11px; }
    </style><div style="flex:1 1 auto;min-height:0;display:flex;flex-direction:column">
      <div id="evo-graph-view" style="position:relative;flex:1 1 auto;min-height:0">
        <div id="evo-graph-host" style="position:absolute;inset:0"></div>
      </div>
      <div id="evo-trace-view" style="display:none;flex-direction:column;flex:1 1 auto;min-height:0;overflow:auto;padding:6px 8px"></div>
    </div>`;
    const { overlay, close } = this._showFormDialog(t("settings.eok"), bodyHtml, true, { footer: "none" });
    const body = overlay.querySelector(".toast-dialog > .dialog-body") as HTMLElement | null;
    body?.classList.add("md-reader");

    const graphView = overlay.querySelector("#evo-graph-view") as HTMLElement;
    const traceView = overlay.querySelector("#evo-trace-view") as HTMLElement;
    const titleEl = overlay.querySelector(".panel-editor-title-text") as HTMLElement | null;
    let inTrace = false;

    const showGraphView = (): void => {
      traceView.style.display = "none";
      traceView.innerHTML = "";
      graphView.style.display = "";
      if (titleEl) titleEl.textContent = t("settings.eok");
      inTrace = false;
    };
    const showTraceView = (node: Record<string, any>): void => {
      graphView.style.display = "none";
      traceView.style.display = "flex";
      // No in-panel header here: the editor card's own top bar already
      // carries the back arrow and the trace title -- adding a second row
      // with a close button just duplicated the exit.
      traceView.innerHTML = `<div id="evo-trace-body"></div>`;
      this._renderEvolutionTrace(traceView.querySelector("#evo-trace-body") as HTMLElement, node);
      if (titleEl) titleEl.textContent = `${t("settings.evolutionTrace")} : ${String(node.title ?? "")}`;
      inTrace = true;
      if (typeof (window as any).lucide !== "undefined") {
        (window as any).lucide.createIcons({ root: traceView });
      }
    };

    // Capture-phase routing while the trace is open: the top-bar arrow
    // means "back to the graph" and must not close the editor card (the
    // exact two-level pattern of the memory editor).
    overlay.addEventListener("click", (e: MouseEvent) => {
      if (!inTrace) return;
      if ((e.target as HTMLElement).closest(".panel-editor-back")) {
        e.stopPropagation();
        e.preventDefault();
        showGraphView();
      }
    }, true);

    const host = overlay.querySelector("#evo-graph-host") as HTMLElement | null;
    if (!host) {
      close();
      return;
    }

    // Node-type accents -- the same palette family as the memory graph, so
    // the two surfaces read as one design system.  These are *categories*,
    // not statuses: a fixed hue per memory type, deliberately independent of
    // the success/warning/info/error vocabulary (which the origin badges use).
    const TYPE_COLORS: Record<string, string> = {
      preference: "#c084fc",
      decision: "#10b981",
      fact: "#6c8cff",
      lesson: "#f59e0b",
      entity: "#ec4899",
      episode: "#64748b",
    };

    // Evolution as a forward-flowing fabric: time runs left -> right, every
    // memory floats on a staggered band so labels never collide, and the
    // store's typed links (supersede lineage plus mentions / co_occurs /
    // contradicts and the rest) draw as the connecting lines — the same
    // relations the memory graph connects with. No decorative axis: the
    // connections are the data.
    const renderGraph = (nodes: Array<Record<string, any>>, edges: Array<Record<string, any>>): string => {
      const byId = new Map(nodes.map((n) => [String(n.id), n]));
      const ordered = [...nodes].sort((a, b) => (a.created_at || 0) - (b.created_at || 0));
      const parentsOf = new Map<string, string[]>();
      for (const e of edges) {
        const f = String(e?.from || "");
        const to = String(e?.to || "");
        if (!f || !to || f === to || !byId.has(f) || !byId.has(to)) continue;
        const lst = parentsOf.get(to) || [];
        lst.push(f);
        parentsOf.set(to, lst);
      }

      const PAD_L = 30;
      const PAD_R = 40;
      const CY = 200; // the flow's centre line
      const BANDS = [-84, -42, 0, 42, 84];
      const H = 400; // head-room for the long-edge arcs' bows
      // Compact flow: ~56px per slot.  Five staggered bands keep equal-
      // height neighbours five slots apart, so short labels never collide
      // even at this density.
      const spanX = Math.max(560, ordered.length * 56, (host.clientWidth || 900) - PAD_L - PAD_R);
      const slot = ordered.length > 1 ? spanX / (ordered.length - 1) : 0;
      const xOf = new Map<string, number>();
      const yOf = new Map<string, number>();
      ordered.forEach((n, i) => {
        const id = String(n.id);
        xOf.set(id, PAD_L + i * slot);
        yOf.set(id, CY + BANDS[(i * 2) % BANDS.length]);
      });

      // The connections: supersede lineage keeps its arrows and dims dead
      // ends; the store's other typed relations draw as thin quiet threads.
      // The bow scales with the edge span and bends away from the flow's
      // centre, so two same-band nodes far apart always draw as a clear arc
      // rather than a flat horizontal line.
      const curves: string[] = [];
      for (const e of edges) {
        const f = String(e?.from || "");
        const to = String(e?.to || "");
        const px = xOf.get(f);
        const py = yOf.get(f);
        const cx = xOf.get(to);
        const cy = yOf.get(to);
        if (px === undefined || py === undefined || cx === undefined || cy === undefined || cx === px) continue;
        const kind = String(e?.kind || "");
        const isSupersede = kind === "supersede";
        const dead = isSupersede && (!!byId.get(f)?.superseded || !!byId.get(to)?.superseded);
        const span = cx - px;
        const dir = (py + cy) / 2 <= CY ? -1 : 1; // bow outward, away from the centre
        const bow = Math.min(120, span * 0.4 + 24);
        curves.push(
          `<path d="M ${px} ${py} C ${px + span * 0.3} ${py + dir * bow}, ${px + span * 0.7} ${cy + dir * bow}, ${cx} ${cy}" fill="none" stroke="var(--text-secondary,var(--border))" stroke-width="${isSupersede ? 1.5 : 0.8}"${dead ? ' stroke-dasharray="4 4" opacity=".3"' : isSupersede ? ' opacity=".7" marker-end="url(#evo-arrow)"' : ' opacity=".28"'}/>`,
        );
      }

      // Node marks: type-coloured dot (ringed when it merged 2+ beliefs),
      // origin badge (blue = machine-initiated autonomy, violet = the
      // dream's distillations), label on the outward side, thin confidence
      // bar.  Hover text rides the unified tooltip.
      const marks = ordered.map((n) => {
        const id = String(n.id);
        const x = xOf.get(id)!;
        const y = yOf.get(id)!;
        const dead = !!n.superseded;
        const deg = parentsOf.get(id)?.length || 0;
        const color = TYPE_COLORS[String(n.type || "")] || "var(--text-secondary,var(--border))";
        const title = String(n.title ?? "—");
        const full = isDemoMode() ? demoItemName("Memory", id || title) : title;
        const name = full.length > 14 ? `${full.slice(0, 13)}…` : full;
        const conf = Math.max(0, Math.min(1, Number(n.confidence || 0)));
        const fill = dead ? "var(--text-muted)" : "var(--text-primary,currentColor)";
        const deco = dead ? ' text-decoration="line-through"' : "";
        const above = y < CY; // label on the outward side
        const textY = above ? y - 16 : y + 20;
        const barY = above ? y - 7 : y + 9;
        const mergeRing = deg > 1
          ? `<circle cx="${x}" cy="${y}" r="7.5" fill="none" stroke="${color}" stroke-width="1.2" opacity=".75"/>`
          : "";
        // Origin badge: info = machine-initiated autonomy, violet = the
        // dream's consolidation (a category accent, not a status -- no
        // semantic token), success = explicit user-guided evolution.
        const origin = String(n.origin || "");
        const originBadge = origin === "autonomy"
          ? `<circle cx="${x - 7}" cy="${y - 6}" r="2.6" fill="var(--info)" opacity=".95"/>`
          : origin.startsWith("dream")
            ? `<circle cx="${x - 7}" cy="${y - 6}" r="2.6" fill="#a78bfa" opacity=".95"/>`
            : origin === "explicit_suggestion"
              ? `<circle cx="${x - 7}" cy="${y - 6}" r="2.6" fill="var(--success)" opacity=".95"/>`
              : "";
        const bar = dead
          ? ""
          : `<rect x="${x + 9}" y="${barY}" width="${Math.max(2, Math.round(46 * conf))}" height="2.5" rx="1.25" fill="${color}" opacity=".8"/>`;
        return `<g class="evo-node" data-node-id="${this.esc(id)}">${mergeRing}<circle class="evo-dot" cx="${x}" cy="${y}" r="3.6" fill="${dead ? "var(--text-muted)" : color}"${dead ? ' opacity=".55"' : ""}/>${originBadge}<text x="${x + 9}" y="${textY}" font-size="11.5" font-weight="560" fill="${fill}"${deco}>${this.esc(name)}</text>${bar}</g>`;
      }).join("");

      const width = Math.ceil(PAD_L + spanX + PAD_R);
      return `<svg width="${width}" height="${H}" viewBox="0 0 ${width} ${H}" style="display:block">
        <defs><marker id="evo-arrow" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L8,4 L0,8 z" fill="var(--text-secondary,var(--border))" opacity=".7"/></marker></defs>
        ${curves}${marks}</svg>`;
    };

    // Paint from the prefetched cache first (instant), then refresh.
    let selectedId = "";
    let graphNodes = new Map<string, Record<string, any>>();
    const paint = (payload: { nodes?: Array<Record<string, any>>; edges?: Array<Record<string, any>> }): void => {
      const raw = Array.isArray(payload?.nodes) ? payload.nodes : [];
      const rawEdges = Array.isArray(payload?.edges) ? payload.edges : [];
      graphNodes = new Map(raw.map((n) => [String(n.id), n]));
      const prev = host.querySelector<HTMLElement>("#evo-tree-scroll");
      const keepTop = prev?.scrollTop || 0;
      host.innerHTML = `<div id="evo-tree-scroll" style="position:absolute;inset:0;overflow:auto">${renderGraph(raw, rawEdges)}</div>`;
      const scroller = host.querySelector<HTMLElement>("#evo-tree-scroll");
      if (scroller) {
        // Left-drag pans the canvas (standard grab behaviour): press on
        // empty canvas, move, release.  A drag that moved > 4px swallows
        // the click so panning never opens a node's trace.
        let dragging = false;
        let moved = 0;
        let sx = 0;
        let sy = 0;
        let sl = 0;
        let st = 0;
        scroller.style.cursor = "grab";
        scroller.addEventListener("pointerdown", (ev) => {
          if (ev.button !== 0 || (ev.target as Element).closest?.(".evo-node")) return;
          dragging = true;
          moved = 0;
          sx = ev.clientX;
          sy = ev.clientY;
          sl = scroller.scrollLeft;
          st = scroller.scrollTop;
          scroller.style.cursor = "grabbing";
          scroller.setPointerCapture(ev.pointerId);
        });
        scroller.addEventListener("pointermove", (ev) => {
          if (!dragging) return;
          const dx = ev.clientX - sx;
          const dy = ev.clientY - sy;
          moved = Math.max(moved, Math.abs(dx) + Math.abs(dy));
          scroller.scrollLeft = sl - dx;
          scroller.scrollTop = st - dy;
        });
        const endDrag = (): void => {
          dragging = false;
          scroller.style.cursor = "grab";
        };
        scroller.addEventListener("pointerup", endDrag);
        scroller.addEventListener("pointercancel", endDrag);
        scroller.addEventListener("click", (ev) => {
          if (moved > 4) {
            ev.stopPropagation();
            ev.preventDefault();
            moved = 0;
          }
        }, true);
        // Wheel: vertical wheel scrolls the flow horizontally (the graph
        // is wider than tall), shift+wheel stays native.
        scroller.addEventListener("wheel", (ev) => {
          if (ev.shiftKey || Math.abs(ev.deltaX) > Math.abs(ev.deltaY)) return;
          ev.preventDefault();
          scroller.scrollLeft += ev.deltaY;
        }, { passive: false });
        const extra = scroller.clientHeight - scroller.scrollHeight;
        // Taller than the viewport: start mid-stream; shorter: center.
        if (extra > 0) scroller.style.paddingTop = `${Math.floor(extra / 2)}px`;
        else if (keepTop > 0) scroller.scrollTop = keepTop;
        else scroller.scrollTop = Math.max(0, Math.round(-extra / 2));
      }
      // Per-node hover (unified tooltip) and click bindings, attached
      // directly after every paint -- nothing can sit between a node and
      // its handler.
      scroller?.querySelectorAll<SVGGElement>("[data-node-id]").forEach((g) => {
        const id = g.getAttribute("data-node-id") || "";
        const n = graphNodes.get(id);
        if (!n) return;
        const conf = Math.round(Number(n.confidence || 0) * 100);
        const tip = [
          String(n.preview || n.title || ""),
          `v${n.version ?? 1} · ${conf}%` + (Number(n.merged || 0) > 0 ? ` · ×${n.merged}` : ""),
        ].filter(Boolean).join("\n");
        if (tip) g.setAttribute("data-tooltip", tip);
        if (id === selectedId) g.classList.add("selected");
        g.addEventListener("click", () => {
          selectedId = id;
          scroller.querySelectorAll(".evo-node.selected").forEach((el) => el.classList.remove("selected"));
          g.classList.add("selected");
          showTraceView(n);
        });
      });
      if (typeof (window as any).lucide !== "undefined") {
        (window as any).lucide.createIcons({ root: host });
      }
    };

    paint(this._evolutionTreeCache || { nodes: [], edges: [] });
    let lastLoad = 0;
    const refresh = async (): Promise<void> => {
      lastLoad = Date.now();
      try {
        const res = await window.electronAPI?.adminFetch("/evolution/tree");
        if (!res?.ok || !res.body) return;
        const data = JSON.parse(res.body);
        this._evolutionTreeCache = data; // next open paints instantly
        paint(data);
      } catch {
        /* keep the painted graph on a failed refresh */
      }
    };
    void refresh();
    // Live refresh: mirrored evolution events re-pull the graph, quiet-window
    // debounced so a chatty engine never repaints under the user's cursor.
    // The subscription removes itself once the card is gone.
    const unsub = subscribe((changed) => {
      if (!overlay.isConnected) {
        unsub();
        return;
      }
      if (changed.has("evolutionEvents") && Date.now() - lastLoad > 4000) void refresh();
    }, ["evolutionEvents"]);
  }

/** Render one node's evolution trace into the drawer panel: the timeline of
 * production (with the autonomy origin run when machine-initiated) ->
 * arbitration (admission signals + confidence moves) -> consolidation
 * (version + confidence + lineage) -> referencing (access counters).
 * Read-only projection of the node's own fields. */
export function _renderEvolutionTraceImpl(this: any, panel: HTMLElement, node: Record<string, any>): void {
    const esc = (v: unknown): string => this.esc(String(v ?? ""));
    const fmtTime = (ts: unknown): string => {
      const n = Number(ts);
      if (!Number.isFinite(n) || n <= 0) return "—";
      try { return new Date(n * 1000).toLocaleString(); } catch { return "—"; }
    };
    const row = (label: string, value: string): string =>
      `<div style="display:flex;gap:8px;font-size:12px;line-height:1.6"><span style="flex:0 0 auto;color:var(--text-muted)">${esc(label)}</span><span style="min-width:0;word-break:break-word">${value}</span></div>`;
    const stepTitle = (icon: string, label: string): string =>
      `<div style="display:flex;align-items:center;gap:6px;margin:10px 0 4px;font-size:12.5px;font-weight:600">${lucideIcon(icon, "lucide")}${esc(label)}</div>`;
    const reasons = Array.isArray(node.reasons) ? node.reasons.filter((r: unknown) => String(r).trim()) : [];
    const history = Array.isArray(node.history) ? node.history : [];
    const isAutonomy = String(node.origin || "") === "autonomy";
    const isDream = String(node.origin || "").startsWith("dream");
    const isGuided = String(node.origin || "") === "explicit_suggestion";

    const produce = `
      ${stepTitle("sprout", t("settings.evolutionTraceProduce"))}
      <div style="font-size:12.5px;font-weight:600;margin-bottom:4px;word-break:break-word">${esc(node.title || "—")}</div>
      <div style="font-size:12px;color:var(--text-muted);margin-bottom:6px;word-break:break-word">${esc(node.preview || "")}</div>
      ${row(t("settings.evolutionTraceProduce"), esc(fmtTime(node.created_at)))}
      ${isAutonomy || isDream || isGuided
        ? `${row(t("settings.evolutionTraceOriginRun"), `${esc(isAutonomy ? node.origin_run || "—" : String(node.origin || ""))}${isAutonomy ? ` · ${esc(node.origin_plan || "")}` : ""}`)}`
        : ""}
      ${!isAutonomy && !isDream && !isGuided && node.session_id ? row("session", esc(String(node.session_id).slice(0, 18))) : ""}
    `;
    const arbitrate = `
      ${stepTitle("scale", t("settings.evolutionTraceArbitrate"))}
      ${reasons.length
        ? `<div style="margin-bottom:4px">${reasons.map((r: unknown) => `<span class="evo-chip">${esc(r)}</span>`).join("")}</div>`
        : `<div style="font-size:12px;color:var(--text-muted)">—</div>`}
      ${history.length
        ? history.map((h: Record<string, any>) =>
            `<div style="font-size:12px;margin-top:4px;word-break:break-word">${esc(String(h?.reason || ""))} <span style="color:var(--text-muted)">→ ${Math.round(Number(h?.confidence || 0) * 100)}%</span></div>`,
          ).join("")
        : ""}
    `;
    const consolidate = `
      ${stepTitle("layers", t("settings.evolutionTraceConsolidate"))}
      ${row(t("settings.evolutionTraceVersion"), esc(`v${node.version ?? 1} · ${Math.round(Number(node.confidence || 0) * 100)}%`))}
      ${Number(node.merged || 0) > 0 ? row(t("settings.evolutionTraceMerged"), esc(String(node.merged))) : ""}
      ${node.superseded ? `<div style="font-size:12px;color:var(--text-muted)">superseded</div>` : ""}
    `;
    const referenced = `
      ${stepTitle("footprints", t("settings.evolutionTraceReferenced"))}
      ${row(t("settings.evolutionTraceCount"), esc(String(node.access_count ?? 0)))}
      ${row(t("settings.evolutionEvidenceConfirmed"), esc(String(node.confirmations ?? 0)))}
      ${row(t("settings.evolutionEvidenceContradicted"), esc(String(node.contradictions ?? 0)))}
      ${row(t("settings.evolutionEvidenceRetrieved"), esc(String(node.retrieval_hits ?? 0)))}
      ${row(t("settings.evolutionTraceReferenced"), esc(fmtTime(node.last_access)))}
    `;

    panel.style.display = "block";
    panel.innerHTML = `
      ${node.preview || node.title ? produce : `<div style="font-size:12px;color:var(--text-muted)">${esc(t("settings.evolutionTraceEmpty"))}</div>`}
      ${arbitrate}
      ${consolidate}
      ${referenced}
    `;
    if (typeof (window as any).lucide !== "undefined") {
      (window as any).lucide.createIcons({ root: panel });
    }
}
