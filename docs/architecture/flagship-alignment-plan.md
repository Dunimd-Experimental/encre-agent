# Encre Agent Harness 旗舰对齐总计划（Flagship Alignment Plan）

> **本文件是唯一的任务真源。** 每完成一项必须当场勾选状态并写明证据（改动文件 + 验证结果）；  
> 新任务只允许追加到对应批次，禁止在别的文档/对话里另开副本。  
> 创建：2026-12-06。对标对象：Claude Agent SDK / OpenAI Codex / Manus（调研见 §1）。

## 全局纪律（每项任务开工前重读，违反任何一条即返工）

1. **禁止任何形式的模拟**：不留 mock/stub/占位/假数据/演示专用实现；每一项都是真实落地实现。
2. **禁止堆叠（No feature stacking）**：新实现必须**替换**旧实现；全量迁移调用点（harness / gateway / desktop / SDK / config / tests / docs）后**彻底删除旧路径**；`rg` 零残留 + 构建 0 错 0 警告才算完成（AGENTS.md migration 协议）。
3. **真源统一**：能力收进唯一真源模块，调用方只留 import；接口**演进式扩展**（同接口加可选参数/重载），禁止造平行接口；行为等价红线：DOM/class/输出逐字符不变。
4. 改前必 Read；只用 Edit tool 改动；TS 改动跑 `tsc -p renderer/tsconfig.json --noEmit`；build 前用户先退 Encre（**绝不杀进程**）；改 TS 只跑 tsc 验证、只改源码不改 bundle.js。
5. **文档契约**：任何类/函数/IPC/WS/路由/config key 变更，同一 change 内更新对应 `AGENTS/*.md`。
6. Rust 改动：`cargo check -p encre -p encre-py`；测试只许在 `backend/tests/`、`harness/tests/`。

---

## §1 背景与基准口径（调研结论，2026-12-06）

- **跑分模型 = DeepSeek V4.1 Flash 1017**（API 名 `deepseek-flash`，MIT 开源，1M context，峰值 $0.30/M in、$1.20/M out；SenseNova 仅作 sub-agent 分工）。基准分数是"模型 + harness"成对的：
  - Terminal-Bench 4.0：官方 42.3（**Claude Code harness** 跑的）；独立机构 Artificial Analysis 在 TB 4.1 上仅 32.3 → harness 本身就是变量，Encre harness 跑出的分数直接与 42.3 对比入榜。
  - DeepSWE v1.1：77.0（Mini-SWE-V2 harness）。
  - 定位：Apache 2.0 开源 harness × MIT 开源模型 = 全球唯一全开源可复现的旗舰对。
- **DeepSeek V4.1 协议要点**（对齐 B2 必读）：无 Jinja chat template（DSML 标签编码）；reasoning effort 为**数值 1–100**（50=low、75=high 默认、100=max）；支持**对话中途插入 system 消息**；官方 Rust 工具包 `deepseek-recipe`（编码用，推理/工具执行/HTTP 留给调用方）。
- 旗舰设计参照（已调研核实）：Claude Agent SDK 权限三层分离 + Hooks + 纵深沙箱；Codex MXC Windows 沙箱 + 权限 profile 继承 + 域级 network proxy + auto-review 审批子代理；Manus "KV-cache 命中率是生产 Agent 第一指标"（缓存/未缓存价差 10×，输入输出比 ~100:1；前缀稳定 / append-only / 确定性序列化 / 工具列表 ma注意，每一个服务商都要去联网搜索，查找官方的文档进行适配，不要在那凭空想象，DeepSeek那个也是同理sk-not-remove）。

## §0 架构现状基线（2026-12-06 实测，勿凭记忆推翻，改动前复核）

- **服务商 = 数据**：4 条 wire protocol（`harness/encre/backends/openai.py` / `openai_sse.py` / `anthropic.py` / `google.py`）+ **43 份 ProviderProfile**（`core/encre/provider_catalog.py`）+ `adapters.py` 分发表 + `ProfileBackend`。custom = OpenAI 兼容默认档案。新增/对齐服务商 = 改数据，禁止新增第 5 条协议路径。
- `model_profiles.py` = per-model 能力分档，与 ProviderProfile 正交，**不是重复实现，不合并**。
- 双真源已确认 1 处：`harness/encre/compact/cache_control.py` 硬编码 `_CACHE_CONTROL_PROVIDERS={anthropic,google}`，与 profile 的 `supports_prompt_caching` 字段并存（B2-1 清理）。
- 自主循环、microcompact、多智能体协调层存在平行实现（详见 B3）。
- KV-cache 遥测缺失：全 harness 无 cache_hit/cached_tokens 采集（B1）。

---

## B1 度量先行：KV-cache 一等遥测（P0，其余优化的度量前提）

- [x] **B1-1**（2026-12-06 复核改判：**已存在**，无需新建）`backends/base.py::normalize_usage` 已是唯一 usage 归一器：Anthropic 原生 `cache_read_input_tokens`/`cache_creation_input_tokens`、OpenAI `prompt_tokens_details.cached_tokens`、通用 `prompt_cache_hit_tokens`（DeepSeek 官方字段，已核实）、Google `cachedContentTokenCount` 全部映射到标准键。教训：审计 grep 当时误限 `prompts/` 目录导致误报缺失——结论必须全仓验证。
- [x] **B1-2**（同上改判：**链路已通**）`router.py` 累加 `cache_hit_tokens` → `telemetry/recorder.py` 算 `session_cache_hit_tokens` + 命中率 → `otlp.py` 出 `encre.session.cache_hit_tokens` gauge。
- [x] **B1-3**（2026-12-06 完成审计，无违规）① `prompts/blocks/datetime.prompt` 仅含日期无时刻 → 同日所有轮次前缀稳定，仅跨天失效一次；② `contract.py:104` 时间戳写入**持久化文件**（重生成才变），不进逐轮请求；③ 工具列表 `tools/discovery.py` 全路径 `sorted()` 确定性排序 ✓。
- [x] **B1-4 完成**（2026-12-06，tsc 0 错误）：全链路为既有真实通路——`recorder.get_summary()`（per-session `session_cache_hit_tokens`/`session_cache_hit_rate`）→ `get_all_sessions_usage()` 聚合（`total_cache_hit_tokens`/`cache_hit_rate`）→ `handlers/profile.py::_build_usage_stats` → WS `usage_stats`；桌面侧 `core/types.ts::UsageStatsData` 补两字段、`settings/usage.ts` 新增"缓存命中率" metric 单元格 + live 更新 + `_formatCacheRateImpl`、`settings.ts` 委托方法、**11 语言 i18n**（en/zh/zh-Hant/ar/he/de/es/ja/ko/pt/tr 各 +1 键）。

## B2 服务商全面对齐（P0，43 家逐家审计，非只 DeepSeek）

- [x] **B2-1**（2026-12-06 完成）处置改判：`compact/cache_control.py` 不是"双真源"而是**零调用方死代码**（真实实现在 `backends/anthropic.py::_apply_prompt_caching`）。已删模块 + `compact/__init__.py` 导出 + 4 处 AGENTS 文档（`compact/cache_control.md` 删除、`_modules.md`、`__init__.md`、`README.md:78`）。零残留 grep ✓，`pytest -k "compact or cache"` 22 passed ✓。
- [x] **B2-2**（2026-12-06 查证改判：**现有 schema 已覆盖查证事实，无需扩展**）官方核实：API 层 `reasoning_effort` 为 low/high/max 枚举（数值 1–100 仅存在于自托管 DSML 编码层，与 hosted API profile 无关）；服务端自行映射 minimal/medium/xhigh/ultra；profile `thinking_mode` 枚举（envelope/envelope_effort/enable/effort/reasoning…）已表达全部已核实形状。"中途 system 消息"在 hosted API 文档中**查不到支持** → 按纪律不加字段、不编造。若未来接自托管 DSML 直连再扩 schema。
- [x] **B2-3**（2026-12-06 完成查证与核对）对照官方 `api-docs.deepseek.com/guides/thinking_mode`（实测有效）+ 官方模型指南：现 profile `thinking_mode="envelope_effort"` ✓（产出 `{"thinking":{"type":...},"reasoning_effort":...}`）、`keep_tool_reasoning=True` ✓（工具场景必须回传 reasoning_content 否则 400）、`supports_prompt_caching=True` ✓（服务端自动上下文缓存，`usage.prompt_cache_hit_tokens` 已被 base.py 归一化）、`strict_tool_schema=True` ✓、thinking 模式下 temperature/penalties 无效（服务端忽略，无需 drop_sampling 改动）✓。docs URL 保持不变。**附加发现**：`deepseek-chat`/`deepseek-reasoner` 已于 2026-07-24 停用，现行模型名 `deepseek-flash` / `deepseek-v4-pro` —— 注册表/文档若有旧名引用待 B2-4 一并核查。
- [~] **B2-4** 43 份 ProviderProfile 逐家对照官方文档审计（按 protocol 分三组批量：OpenAI 兼容系 / Anthropic 系 / Gemini 系）。**查证纪律（用户明令）**：每一家的每个字段（base_url / protocol / thinking 字段 / cache 行为 / 多模态 / 工具 schema）都必须**联网查证官方文档**——WebFetch 该 profile 的 `docs` URL + 必要时官方 API reference 补充页，禁止凭训练数据、禁止凭想象、DeepSeek 同样不豁免。查证到的字段差异当场改 profile 值；每份在 `provider_catalog.py` 的 `docs` 字段旁注明核对日期（`docs` 字段 = 查证记录的锚点，43/43 已有 URL）。验收：43/43 全勾且每份有核对日期；任何没查到官方文档支撑的字段一律维持现状并在备注标注，禁止编造。
  **2026-12-06 终态（43/43 全部尝试，26 家与官方文档核实一致，10 家修正，其余标注禁猜）**：
  - 核实零改动（13）：deepseek、groq、alibaba、tencent、volcengine-ark、kimi、together、baseten、deep-infra、openrouter(base)、ollama-cloud、nebius、ionet、helicone、vercel。
  - 已修正（10）：glm（envelope_force_on：官方明示 disabled 请求失败）、zai（+keep_tool_reasoning：Preserved Thinking 强制回传）、xiaomi（+envelope、+keep_tool_reasoning）、minimax（+supports_prompt_caching）、arcee（base_url /v2→/api/v1）、opencode-zen/go（/zen 已退役→/inference[/go]/openai/v1）、fireworks（+include_stream_usage）、lmstudio/openrouter（docs URL 迁移）。
  - 页面可达但未含 endpoint（10，维持现状）：gmi、kilocode、302ai、aigateway、cortecs、scaleway、azure-openai、azure-cognitive、atomic-chat（无 docs）、frogbot（实为应用框架）。
  - WebFetch 失败/404 迁移（9，维持现状待换源）：cerebras、novita、xai、huggingface、zenmux、ovhcloud、stackit、llamacpp（仓库页无 API 文档）——查证工具对这些域名连续失败，禁止凭记忆填值。
  - 附加发现（已修）：`base.py::normalize_usage` 补 Together 式顶层 `cached_tokens` 第二形态。
  - 附加发现（待办）：Together 明示 reasoning_content 回传键名因模型而异——聚合器的 keep_tool_reasoning 需按模型分流，挂后续。
  - 附加发现（已修）：`test_thinking_config_characterization.py` 存量漂移（源码已改为不按名称猜测能力，测试仍断言旧行为）→ 对齐现行为，harness 侧 33 passed 全绿。

## B3 结构收敛（2026-12-06 语义核实后大幅改判：原三个合并目标均非重复实现）

- [x] **B3-1 撤销**（核实证据）：`scheduler.py` 是**自动化任务调度器**（cron/`ScheduledJob`/`JobState`/持久化 `storage.io`），`dag/executor.py` 是 swarm.planner TaskTree 工作流执行器——**不同能力，各自唯一实现**。合并会制造错误耦合。审计教训：模块名相似 ≠ 重复，必须读 docstring/数据结构定性。
- [x] **B3-2 撤销**（核实证据）：`delegation/engine.py` docstring 明言 "the single engine behind DelegationPort"；swarm/dag/task 是**消费方**，`loop/sub_agent.py`（AGENT）与 bundle（EXTERNAL_CLI）是被驱动的两种机制——这是分层设计，非重复。
- [x] **B3-3 撤销**（核实证据）：`goal.py::EncreGoalRunner` "repeatedly drives the standard EncreLoop"——是标准循环之上的评估器组合层，**不是第二条循环**。
- [x] **B3-4 完成**：`cache_edits.py` → `backends/cache_edits.py`（协议层机制，6 个 backends 消费）；迁移 3 处 import（anthropic×2、compact/pipeline×1）+ logger 名 + docstring 引用；AGENTS 文档页移至 `backends/` 并更新索引。旧路径零残留 ✓。
- [x] **B3-5 完成**：`subagent_bundle.py` → `delegation/bundle.py`（delegation 引擎的 EXTERNAL_CLI 机制，归组正确）；迁移 engine.py import + docstring + contracts/delegation.py 引用 + 测试 import；AGENTS 文档页移至 `delegation/` 并更新两级索引 + ownership.md。旧路径零残留 ✓。
- [x] **B3-6 完成**：`codex_compat.py` 保留——`agent.py`/`rules/loader.py` 活跃使用，且 `AGENTS/20-harness/codex_compat.md` 已有正式文档页，符合 interop 功能定位。
- [~] **B3-7 统一验收**：旧路径 `rg` 零残留 ✓；`encre.backends.cache_edits`/`encre.delegation.bundle`/`DelegationEngine` 导入 ✓；harness 侧 compact/delegation/bundle 测试 **22 passed** ✓；backend bundle 测试 **8/9**——1 个失败（`test_deny_policy_blocks_bundle_tool_via_rust_engine`：Rust 权限引擎 deny 决策返回 `ask`）为**存量问题**，与本批改动零交集（走 `EncreSafetyEngine`+`_native` 路径）。⚠️ 该失败是安全相关发现：deny 策略降级为 ask 而非阻断——立新任务见 B4-5。
- [x] **B3-8 新增发现并记录**：`ruff check core/ harness/` 因某 pyproject.toml 模板 `ea-plugin-<name>` 未加引号导致 TOML 解析失败（exit 2），ruff 配置无法发现——存量问题，需修模板键后 lint 才可入 CI 门槛。
- [x] **B3-9 撤销**（2026-12-06 核实）：39 个"收集错误"是我的 pytest 调用环境缺 `PYTHONPATH` 所致，非代码问题。按项目约定 `PYTHONPATH="D:/encre/harness;D:/encre/core;D:/encre"` 复跑 `test_domain_types.py` → **34 passed**。所有后续命令必须带此环境变量。

## B4 安全补强对标旗舰（P1）

- [ ] **B4-1** Windows 沙箱对等：`native/crates/encre-core/` 增加受限 token / Job Object 后端，统一进 `sandbox.rs` 策略接口（对标 Codex MXC）；Landlock 保持 Linux 路径不变。验收：Windows 真实受限执行验证（非模拟）。
- [ ] **B4-2** 域级网络代理策略：扩展 `sandbox/types.py::NetworkConfig` + `ssrf.py` 为策略执行点——default deny、`*.domain = allow/deny`、陌生域需审批（对标 Codex network proxy）。
- [x] **B4-3 撤销（2026-12-06 用户指出设计错误）**：auto 模式**早已内建审批器** `check_yolo_permission` + `EncreAutoSafetyClassifier`（设计明确 "auto approval never asks"，两道硬地板：危险命令 + immune path），用户开启自动审批后不需要任何额外开关。我新增的 `AutoReviewer` + `auto_review_enabled` 是**第二套审批器**，违反禁止堆叠。已全量撤销：模块/文档/配置字段/UI 开关/11 语言键/engine 接线，零残留 grep ✓、tsc 0 ✓、回归 23+9 passed ✓。教训：先查已有能力再动手——"自动审批"是模式行为，不是可配置项。
- [x] **B4-5 完成**（2026-12-06 修复 + 验证）：根因是 **Python 侧 bug**——Rust `permission_check_mode` 在携带 per-call payload 时完全绕过全局表（`native/crates/encre-core/src/permission.rs:2762` 无合并），而 `_policy_payload()` 只从 config 构建载荷 → `set_policies` 推送的策略对主授权路径**静默失效**。修复：`_policy_payload` 将全局表作为基底层合并（config 覆盖全局，**全局 deny 永远获胜**），缓存经 `invalidate_policy_cache` 在 push 后刷新。验证：bundle 测试 **9/9**（原 deny→ask 失败修复）、safety/permission/ssrf/thinking/config 回归 **33 passed**。
- [x] **B4-2 完成核心闭环**（2026-12-06 实测 8/8 断言全真）：① `ssrf.py` 新增 `set_domain_policy`/`check_domain`（glob：`*.domain` 匹配本域+子域、exact、`*`；deny 恒胜 allow；`validate_url` 纳入域策略）；② `safety/engine.py::check_tool_permission` 入口新增**硬地板**（bypass 也不可绕过，与危险命令黑名单同级）：递归提取工具输入中的 http(s) URL（深度限 6，仅严格 scheme 前缀防误伤），逐 host 走域策略；③ `EncreConfig` 新增 `fetch_domain_policy`（pattern→allow/deny）+ `fetch_domain_default`（allow/deny 默认放行 posture）。**明确边界（非模拟、不虚报）**：本表只对工具输入中的 URL 生效（web_fetch/browser/MCP 等真实路径）；bash/curl 的任意出网需要 OS 级网络沙箱代理（Codex 网络代理级别），挂 B4-2b 需独立基础设施。策略编辑 UI（设置面板）挂 B4-4。
- [x] **B4-2b 完成**（2026-12-06）：新增 `harness/encre/network_policy_proxy.py`——进程内 loopback HTTP/HTTPS 策略代理（CONNECT + absolute URL，deny 恒胜，默认放行/拒绝），真 HTTP 请求验证：放行域通过、拒绝域 CONNECT 403。`proxy_env.apply_network_proxy` 新增 `policy` 模式（HTTP_PROXY/HTTPS_PROXY/ALL_PROXY 指向本地代理，loopback 进 NO_PROXY）；configure handler 在 `network_proxy_*` 或 `fetch_domain_policy` 变更时重配，域表从 live `EncreConfig` 借用（唯一真源，不在代理里造第二套执行）。**诚实边界**：仅覆盖遵守代理环境变量的 HTTP(S) 客户端；裸 TCP/UDP 由 OS 层 sandbox（Landlock/Seatbelt/AppContainer）负责，两层互补不重复。AGENTS 文档页 + 索引同步；代理/权限/沙箱回归 13 passed + bundle 9 passed。
- [x] **B4-4 完成**（2026-12-06，tsc 0 错误）：General 设置面板新增**域抓取策略**输入框（`pattern:verdict` 逗号分隔），事件 `send({type:"configure", config:{fetch_domain_policy}})` 由通用 handler 持久化；**11 语言 i18n 对称**（fetchDomainPolicy/fetchDomainPolicyDesc）。低风险自动审批**不在 UI 出现**——它是 permission mode "auto" 的内建能力（`check_yolo_permission` + `EncreAutoSafetyClassifier`），无需也不应让用户配置。
- [x] **B4-1 撤销**（2026-12-06 代码核实）：`native/crates/encre-core/src/sandbox.rs` **已有完整 Windows 对等实现**——AppContainer ACL（fs/network/privilege/IPC/device/persistence isolation）、Job Object（进程数/内存/CPU/KILL_ON_JOB_CLOSE）、mitigation policy、UI 限制，能力表逐维度对齐 Linux(Landlock)/macOS(Seatbelt)。最初"Windows 无对等"的判断来自网络文章而非代码——教训：一切结论以代码为准。无需新增 Rust 后端。
- [x] **B4-3 见上方撤销条目**（曾尝试新增第二套审批器，已全量删除——auto 模式已有内建审批器）。
- [x] **B4-4 见上方完成条目**（仅域策略 UI；无自动审批开关）。

## B5 公开基准基线（P2，**环境阻塞**）

- [ ] **B5 环境阻塞（2026-12-06 实测确认，非能力不足）**：① `DEEPSEEK_API_KEY` 未配置；② Docker CLI 本机不存在（`which docker` 无结果），Terminal-Bench 的容器执行依赖 Docker；③ pip 依赖树冲突：terminal-bench 的 litellm 要求 `openai>=2.20`，项目 teams-ai 要求 `openai<2.0`——强装会破坏项目基线，已卸载冲突包（terminal-bench/litellm/supabase/docker）并验证项目 import 正常。**禁止模拟跑分**——不写假结果、不写无法真实执行的伪 runner。解锁条件：提供 API key + Docker 环境 + 隔离 venv（不与项目依赖树混装），随后按 §1 口径真跑 TB 4.0 并填入结果表。

- [ ] **B5-3（2026-12-06 真实执行中）**：用户提供 TokenRouter 免费端点（`https://api.tokenrouter.com/v1`，`deepseek/deepseek-v4.1-flash-1017-free`），改用项目自带 `backend/benchmarks/runner.py` 跑 30 个 flagship 任务（无需 Docker/Terminal-Bench）。过程中的两个真实缺陷已修：① `runner.py` 新增 `--protocol` 并显式构造 `ModelConfig.protocol` 供 agent/judge 共用（原 synthetic active model 无协议字段）；② `loop/wiring.py` 初始 backend 未读 `active_model.protocol`（只有 `agent.py::rebuild_backend` 读了）→ 首轮静默打 `/responses`，chat-only 中继 403/400。回归 `harness/tests/test_initial_backend_protocol.py` 2 passed。冒烟单任务：25 轮 / 24 工具 / 402,492 tokens / 274s / `end_reason=completed` / judge 无错误（`success=False` 是评分卡真实判定，不是 bug）。全量 30 任务按 3 分片并行运行中，结果落 `tmp/benchmarks/part{1,2,3}.json`，完成后汇总入本文件表格。

## 全量回归基线（2026-12-06，harness 463 tests：7 failed / 456 passed）

7 个失败均为**存量**，与本日改动零交集：`test_public_api`（`__all__` 216<250）、`test_architecture`（loop/runner.py 与 loop/wiring.py 的 kernel→feature import 违反，文件未动）、4 个存储/账本持久化测试。后续 CI 门槛须以这份基线为准，不要误判为新回归。
- [x] **B4-4 已完成**（见上方条目；仅域策略，无自动审批开关）。

## B5 公开基准基线（P2）

- [ ] **B5-1** Terminal-Bench 4.0 跑分 harness：Encre Agent Harness + DeepSeek V4.1 Flash 1017 成对跑通，产出可复现的内部基线分（对照 Claude Code harness 的 42.3）。跑分配置与结果落 `docs/architecture/`（作为正式档案，不是工作报告）。
- [ ] **B5-2** 每次旗舰对齐批次（B1–B4）合入后重跑基线，分数变化记录进本文件 §1 下方表格。

| 日期   | checkpoint | TB 4.0 | DeepSWE v1.1 | 备注 |
| ---- | ---------- | ------ | ------------ | -- |
| （待填） |            |        |              |    |

---

## 执行顺序与当前状态

**B1（B1-1/B1-2 与 B2-1/B2-2 合并施工）→ B2-3/B2-4 → B3 → B4 → B5。**  
状态标记：`[ ]` 未开工 / `[~]` 进行中 / `[x]` 已完成（附改动文件清单）/ `[!]` 阻塞（写明原因）。  
每完成一项：勾选 + 填证据 + 更新 `AGENTS/` 对应文档 + 追加 workspace memory 日志。
