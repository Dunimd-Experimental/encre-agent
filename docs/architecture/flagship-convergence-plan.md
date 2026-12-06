# Encre Agent 旗舰基座收敛方案

> 状态：已执行（P0-a / P0-b / P0-c / P1-a / P1-b / P2-a / P2-b 全部完成，遗留项见“进度台账”）
> 范围：Encre Agent Core（Rust）、Encre Agent Harness（Python 基座）、Python Gateway（产品层）、
> Encre Agent Desktop、插件系统、构建与文档
> 本文是唯一执行清单。每一批完成后回填“进度台账”，上下文丢失后从台账最后一行继续。

***

## 1. 目标与硬约束

### 1.1 目标

1. **能力下沉**：Rust Core 已有的能力，Python 端只做调用，不再二次实现；Rust 没有的关键能力（工具执行管线、状态账本）继续下沉。
2. **单一实现**：每个能力只保留一条旗舰路径，新增必须替换旧实现，禁止并行堆叠。
3. **自进化系统**：记忆与进化合并成一条完整体系链，服务所有 Agent 模式，而不是独立模块。
4. **权限链唯一**：模型调用的工具、Agent 执行过程中的动作、前端触发的调用，全部由 Rust 权限引擎统一拦截或放行。
5. **产品层适配基座**：产品层不留基座已废弃的入口。
6. **桌面通道收敛**：只保留加密 WS + IPC；明文 HTTP 改 HTTPS 或改走 IPC；CDP 统一管理。
7. **插件系统契约单源**。

### 1.2 硬约束

* 每次改动后编译必须 0 错误 0 警告（`cargo check -p encre -p encre-py`、`ruff check --select F,E9`、`python -m compileall`）。
* 不写测试、不跑测试。
* 不改版权头。
* 优先改现有文件，不为“新架构”铺一堆新目录。
* 迁移完成后 `rg` 旧符号必须零残留。

***

## 2. 分层与所有权（事实基线）

| 层                   | 路径                                       | 负责                                         | 不负责        |
| ------------------- | ---------------------------------------- | ------------------------------------------ | ---------- |
| Encre Agent Core    | `native/crates/encre-core/`              | 权限决策、bash 安全、沙箱、搜索、diff、tokenizer、BM25、LSP | 会话、协议、UI   |
| PyO3 绑定             | `native/crates/encre-py/`                | `_native` 扩展导出                             | 业务逻辑       |
| Encre Agent Harness | `harness/encre/`                         | 回合循环、后端、工具、技能、插件、记忆、自进化、安全策略编译             | 传输协议、UI、IM |
| Python Gateway      | `core/encre/`                            | WS/HTTP 服务、IM 网关、设置、目录                     | 决策逻辑       |
| Encre Agent Desktop | `desktop/`                               | 窗口、托盘、IPC、渲染层、ESD                          | Agent 逻辑   |
| 插件                  | `core/ea_tools/`、`sdk/`、`cli/`、`ea-cwh/` | 插件包、UI 契约、CLI、离线目录                         | 核心能力       |

数据流：IM / Desktop → `core/encre`（WS 或网关）→ `harness/encre`（`EncreLoop`）→ `encre.native` → `encre-core`，事件反向回传。

***

## 3. 已核实的问题清单

> 行号为核实时快照，改动后以符号名为准。

### 3.1 权限链（决策点分散）

| #  | 位置                                                                                                 | 问题                                                                     |
| -- | -------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------- |
| P1 | `harness/encre/loop/phases/tools.py:185` `_evaluate_permission_rules`                              | Python 侧第二套规则引擎，先于 Rust 决策，`allow` 可越过免疫路径与危险命令地板                      |
| P2 | `harness/encre/loop/phases/tools.py:525`、`:1173`                                                   | 两处调用同一 Python 规则引擎（主工具 + 次工具），逻辑重复                                     |
| P3 | `harness/encre/loop/phases/tools.py:546-558`                                                       | `is_destructive` 允许后再升 `ask` 的 Python 分支，与 Rust 危险级重复                  |
| P4 | `harness/encre/safety/engine.py:704` `_sync_policies_to_native`                                    | 只在 `codex_compat.py:612` 被调用，`config.permission_settings` 启动时并未推入 Rust |
| P5 | `native/crates/encre-core/src/permission.rs` `permission_set_policies` / `permission_get_policies` | 进程级全局策略表，多会话共享，会话策略互相污染                                                |
| P6 | `native/crates/encre-core/src/permission.rs` `permission_set_mode`                                 | 全局模式槽，Python 侧已无人调用，仅测试使用                                              |

### 3.2 依赖环

| #  | 位置                                            | 问题                                                      |
| -- | --------------------------------------------- | ------------------------------------------------------- |
| D1 | `harness/encre/pluginapi/__init__.py:103-104` | 基座反向 import 产品层 `encre.gateway.*`                       |
| D2 | `core/pyproject.toml:32`                      | 产品层依赖 `encre-harness==0.5.1`（正常方向），但基座的反向依赖使 import 图成环 |
| D3 | `harness/encre/kernel/services.py`            | 共享注册表由基座持有，产品层注入路径不唯一                                   |

### 3.3 记忆与进化（两套体系）

| #  | 位置                                                                                                                        | 问题                                             |
| -- | ------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------- |
| M1 | `harness/encre/memdir/layers.py:290` `MemoryLayerStore`                                                                   | 记忆真相源                                          |
| M2 | `harness/encre/memdir/system.py`                                                                                          | 另一套文件级 facade，与 M1 职责重叠（**核实后不是重复：文件层与图谱层是上下层，不合并**）                        |
| M3 | `harness/encre/improve/evolution/engine.py:131` + `:928` `get_shared_evolution_engine`                                    | 进化侧独立进程级单例，与记忆侧无共享生命周期                         |
| M4 | `harness/encre/events/ledger.py:412` `EventSourcedBus` 与 `harness/encre/improve/evolution/event_store.py:68` `EventStore` | 两套事件账本（**已收敛：`EventStore` 无写入方，已删除**）                                         |
| M5 | `harness/encre/memdir/semantic.py`                                                                                        | 工作层/巩固层与 `judgment.py`、`consolidation.py` 重复计算 |

### 3.4 桌面通道

| #  | 位置                                           | 问题                                       |
| -- | -------------------------------------------- | ---------------------------------------- |
| T1 | `desktop/renderer/src/core/ws.ts:101`        | `ws://localhost:<port>/ws`，应用层加密但 TCP 明文 |
| T2 | `desktop/main.ts:4343`、`:5867`               | 明文 `http://localhost:<port>/stats`       |
| T3 | `desktop/main.ts:3732` `adminFetch`          | 明文 HTTP 管理通道 IPC 包装，与 T2 并存              |
| T4 | `desktop/main.ts:227`、`:6314` `plugin-asset` | 自定义协议读本地资源，散落多处                          |
| T5 | `desktop/main.ts:5368`、`:5644`               | CDP `debugger.attach("1.3")` 两处分散        |
| T6 | `core/encre/server/app.py:783-784`           | 启动日志只声明 `ws://` 与 `http://`，无 TLS        |

### 3.5 构建与版本

| #  | 位置                                                                                      | 问题                                       |
| -- | --------------------------------------------------------------------------------------- | ---------------------------------------- |
| B1 | `build.py:743` 与 `desktop/build.js:159`                                                 | 两处各自 `cargo build --release -p encre-py` |
| B2 | `ea-cwh/pyproject.toml:27` = `0.20261001.5` vs `ea-cwh/ea_cwh/__init__.py:74` = `0.1.0` | 版本双源不一致                                  |
| B3 | `ea-cwh` catalog                                                                        | 离线目录需由 `catalog.d/` 合并生成                 |

### 3.6 插件契约

| #  | 位置                                               | 问题                                              |
| -- | ------------------------------------------------ | ----------------------------------------------- |
| X1 | `cli/ea_plugin_cli/__main__.py:353`              | 槽位来自 contract JSON，但 UI 侧 `setSlot` 接受任意 anchor |
| X2 | `cli/ea_plugin_cli/__main__.py:860` `cmd_verify` | 校验覆盖面不足（仅 name/version 级）                       |

***

## 4. 收敛设计

### 4.1 权限链：Rust 单一决策

**唯一入口**：`encre_core::permission::permission_check_mode(tool_name, args, mode)`。

**决策层级（Rust 内部严格顺序）**

| 步骤 | 内容                                     | 说明                                                |
| -- | -------------------------------------- | ------------------------------------------------- |
| 0  | 结构化规则 `deny`                           | 最高优先级，连 always-allow 列表也能否决                       |
| 0a | always-allow 列表                        | `web_fetch`/`todo` 等无副作用工具                        |
| 0b | 免疫路径地板                                 | `.git`/`.claude`/`.ssh`/shell init/受保护控制面，任何模式不可写 |
| 0c | 插件所有权地板                                | 插件停用即拒绝其工具                                        |
| 1  | 显式 `deny`/`ask` 工具策略                   | 自定义模式生效                                           |
| 2  | 显式 `deny`/`ask` 能力策略                   | 同上                                                |
| 3  | 危险命令黑名单 + 学习型策略                        | tightening-only，`deny` 永远压过 `ask`                 |
| 3b | 结构化规则 `ask`/`allow` + `default_effect` | 位于地板之后，规则无法放行黑名单命令                                |
| 4  | `allow` 工具策略                           |                                                   |
| 5  | `allow` 能力策略                           |                                                   |
| 6  | 未配置默认                                  | 按工具危险级 × 模式（bypass/auto/accept\_edits/default）    |

**Python 侧只做三件事**

1. 推送状态：模式（每次调用携带）、策略表、规则表、工具危险级、受保护路径、危险模式表。
2. 调用决策：`EncreSafetyEngine.check_tool_permission()` → `_native.permission_check_mode`。
3. 上报与回写：`ask` → 前端确认 → `permission_record_decision`。

**删除**

* `phases/tools.py` `_evaluate_permission_rules` 及全部辅助函数（`_PERMISSION_PRIMARY_ARG_KEYS`、`_normalize_rule_effect`、`_has_pattern_wildcard`、`_tool_primary_arg`、`_rule_pattern_matches`）。
* `phases/tools.py` `is_destructive` 升 `ask` 分支（语义已由危险级 + `accept_edits` 的 `is_edit_family` 覆盖）。
* `config.get_permission_rules()` 的每调用缓存（改由引擎持有，Python 仅在配置变更时推送）。

**新增**

* Rust：`PermissionRule`、`RuleState`、`permission_set_rules`、`permission_get_rules`、`evaluate_rules`、`fnmatch_match`。
* PyO3：`permission_set_rules`、`permission_get_rules`。
* Harness：`EncreSafetyEngine.set_permission_rules()`；`__init__` 内统一推送 config 策略与规则。

**多会话正确性**：策略与规则改为“调用时携带”后，全局表只保留进程级内容（黑名单、学习型策略、插件策略、受保护路径）。若评估认为成本过高，退一步方案是保留全局表但强制每次 `set_permission_policies` + `set_permission_rules` 成对推送，并在引擎侧按 `session_id` 分桶。

### 4.2 依赖环拆除

1. 把 `Platform`、`PlatformConfig`、`GatewayAdapterSpec` 的连接器契约下沉到基座 `harness/encre/contracts/gateway.py`（纯类型，无运行时依赖）。
2. `harness/encre/pluginapi/__init__.py` 从基座契约导入，删除对 `encre.gateway.*` 的 import。
3. 产品层 `core/encre/gateway/platform_registry.py` 从基座契约重新导出同一类型，保证实例身份一致（不是两份 dataclass）。
4. 共享注册表只由 `kernel/services.py` 持有，产品层通过注入函数获取，不在 import 期拉运行时单例。

**验收**：`python -c "import encre.pluginapi"` 不触发 `encre.gateway` 导入；`rg "from encre.gateway" harness/` 零命中。

### 4.3 自进化系统（记忆 + 进化合并）

**定位**：不是新增第三套模块，而是把已有 memdir 与 improve/evolution 收敛成一条链，对外呈现为一个系统。

**统一账本**：`events/ledger.py` 的 `EventSourcedBus` 为唯一写入账本；`improve/evolution/event_store.py` 改为基于账本的只读投影（或整体删除，由账本查询替代）。

**统一 facade**：`harness/encre/contracts/ports.py` 的 `EvolutionPort` 契约 + `harness/encre/improve/evolution/port.py` 的 `DefaultEvolutionPort` 实现（不新建 `selfevolution/` 包：新目录等于第二套入口）。

| 能力                 | 内部实现                                            | 说明                               |
| ------------------ | ----------------------------------------------- | -------------------------------- |
| `record()`         | `memdir/judgment.py` + `ledger`                 | 每回合写入候选记忆与事件                     |
| `recall()`         | `memdir/layers.py` + `BM25`（Rust）               | 召回走 Rust 检索内核                    |
| `profile()`        | `answer_lessons.py` + `judgment.py`             | 用户画像：语言风格、操作习惯、意图偏好              |
| `digest_session()` | 新增，读 `sessions/*.jsonl`                         | 深度理解历史会话，抽取目标/偏好/失败模式            |
| `groom()`          | `memdir/groom.py` + `ArbitrationQueue`          | 主动调工具优化记忆，`ProactiveGovernor` 限流 |
| `consolidate()`    | `memdir/consolidation.py` `NightlyConsolidator` | 空闲/夜间巩固                          |
| `evolve()`         | `improve/evolution/engine.py` 策略集               | 工具经验、反馈、技能结晶、梦境蒸馏                |
| `tree()`           | `memdir/consolidation.py:725` `evolution_tree`  | 对外可观测的进化树                        |

**统一生命周期**：会话开始加载画像 → 回合结束记账 → 空闲巩固 → 跨会话迁移。单例由 `get_shared_evolution_engine()` 提供，但必须复用 `memdir.layers.project_scope` 做项目作用域隔离。

**接入所有模式**：`PhaseContext` 暴露 `evolution` 只读属性（指向 `loop.evolution_port`），default/spec/goal/task/swarm 全部通过同一实例，禁止各模式自建。

**不合并上下层**：`memdir/system.py`（文件层 facade）与 `memdir/layers.py`（图谱 store）是上下层，保持现状；`memdir/semantic.py` 的工作层/巩固改为该 store 的投影。

**工具面**：`memory_create/read/update/delete/search/profile` 统一走 facade；`session_digest`、`profile_refresh` 经 `EvolutionPort.digest_session()` / `recall(profile=True)` 提供，复用现有工具注册机制，不新建目录。

### 4.4 桌面通道收敛

| 项              | 现状                             | 目标                                |
| -------------- | ------------------------------ | --------------------------------- |
| WS             | `ws://` + 应用层 AES-GCM          | `wss://`（自签证书，首启生成，指纹固定）+ 应用层加密双层 |
| `/stats`       | `main.ts:4343`、`:5867` 明文 HTTP | 走 IPC `adminFetch`，删除明文 fetch     |
| admin HTTP     | `main.ts:3732` `adminFetch`    | 保留 IPC，主进程内部用 HTTPS 访问后端          |
| `plugin-asset` | `main.ts:227`、`:6314`          | 保留自定义协议，收敛到单一 asset resolver      |
| CDP            | `main.ts:5368`、`:5644`         | 单一 `DevtoolsManager`，仅在调试开关下启用    |
| 密钥来源           | `renderer/src/core/crypto.ts`  | 由主进程经 IPC 下发，渲染进程不再持有派生逻辑         |
| ESD 子窗         | 独立 WS 客户端                      | 复用主窗连接，通过 `webContents.send` 广播   |

**后端**：`core/encre/server/app.py` 增加 TLS 监听参数；启动日志声明实际协议；无证书时在 `127.0.0.1` 上退回加密 WS 但明确告警。

### 4.5 插件系统

1. 契约单源：`sdk/build.mjs` 生成 `contract.json`；`sdk/contract.ts` 与 CLI `verify` 都从它派生，槽位枚举只定义一次。
2. `setSlot` 只接受契约槽位，未知 anchor 构建期失败。
3. `verify` 扩展：manifest schema、entry point 可导入、权限声明与 `permission_set_plugin_*` 一致、wheel 哈希。
4. `publish` 顺序：构建 → 校验 → 提交（签名环节未落地：第三方插件没有发布方密钥契约，`sign_package` 只覆盖随包签名，强行接入等于新造密钥体系，违反“不新增未要求功能”）。
5. 插件工具危险级在激活时通过 `permission_set_tool_danger_levels` 注册进 Rust，不在 Python 侧二次判定。

### 4.6 构建、版本、文档

| 项                | 目标                                                                              |
| ---------------- | ------------------------------------------------------------------------------- |
| `_native` 编译     | 只有 `build.py:build_native` 执行 `cargo build`；`desktop/build.js` 只拷贝最新产物，无产物时明确报错 |
| 版本               | `pyproject.toml` 为唯一源；`__version__` 运行时读包元数据                                    |
| catalog          | `ea-cwh` 由 `catalog.d/` 合并生成 `catalog.json`，CI 校验非空                             |
| `build.py clean` | 修正路径，覆盖 `_native` 全平台后缀                                                         |
| AGENTS 文档        | 每批同步对应 `AGENTS/*.md`                                                            |

***

## 5. 分批执行计划

每批结束必须：`cargo check` 0 warning → `ruff check --select F,E9` → `compileall` → `rg` 残留扫描 → 同步 AGENTS 文档。

| 批次       | 内容                 | 主要文件                                                                                 | 验收                                     |
| -------- | ------------------ | ------------------------------------------------------------------------------------ | -------------------------------------- |
| **P0-a** | 权限链收敛为 Rust 单决策    | `permission.rs`、`encre-py`、`safety/engine.py`、`phases/tools.py`、`native.py`          | 规则/免疫/黑名单三层顺序正确；Python 无规则引擎；配置策略启动即生效 |
| **P0-b** | 依赖环拆除              | `pluginapi/__init__.py`、`contracts/gateway.py`、`gateway/platform_registry.py`        | `harness` 不 import 产品层                 |
| **P0-c** | 桌面通道收敛             | `desktop/main.ts`、`preload.ts`、`renderer/src/core/ws.ts`、`crypto.ts`、`server/app.py` | 无明文 HTTP 决策通道；CDP 单点                   |
| **P1-a** | 自进化系统合并            | `memdir/*`、`improve/evolution/*`、新增 `selfevolution/`、`events/ledger.py`              | 单一账本、单一 facade、全模式接入                   |
| **P1-b** | PhaseContext 最小能力面 | `loop/phase_api.py`、phase mixin                                                      | 阶段只能看到契约内能力                            |
| **P2-a** | Rust 下沉执行管线与账本     | `encre-core`、`encre-py`                                                              | 工具状态账本由 Rust 持有                        |
| **P2-b** | 构建/版本/插件契约         | `build.py`、`desktop/build.js`、`ea-cwh`、`cli`、`sdk`                                   | 单一编译者、单一版本源、契约单源                       |

### 进度台账

| 批次 | 状态 | 备注 |
| ---- | --- | --- |
| P0-a | 已完成 | Rust 新增 `PermissionRule`/`RuleState`/`PolicyOverrides`/`evaluate_rules`，`permission_check_mode` 加第 4 个可选参数；PyO3 加 `policy_json=None` 与 `permission_set_rules`/`permission_get_rules`；Python 删除规则引擎与 `is_destructive` 升 ask，改为每次调用携带会话策略。 |
| P0-b | 已完成 | 契约下沉到 `harness/encre/contracts/gateway.py`；`pluginapi` 顶层不再 import 产品层；evolution 的 gateway hook 改走 `kernel.services` 注入缝。 |
| P0-c | 已完成 | 后端 `tls` 可选参数 + 自签证书；桌面 `LOCAL_TLS`/`localUrl`/`localFetch` 单点出网（原 13 处 `http://` 收敛）；`DevtoolsManager` 统一 CDP；`getServiceStatus` 返回 `scheme`。 |
| P1-a | 已完成 | `LedgerEvent.domain` + `publish(domain=)` + `replay(domain=)`；删除 `improve/evolution/event_store.py`（`EventStore`/`StoredEvent` 无写入方）；`EvolutionPort` 扩展 `recall(profile=)`/`digest_session`/`groom`。 |
| P1-a | 已完成 | `LedgerEvent.domain` + `publish(domain=)` + `replay(domain=)`；删除 `improve/evolution/event_store.py`（`EventStore`/`StoredEvent` 无写入方）；`EvolutionPort` 扩展 `recall(profile=)`/`digest_session`/`groom`，`PhaseContext.evolution` 作为全模式唯一接缝。 |
| P1-b | 已完成 | `PhaseContext.loop` 收为 `_loop`，对外只剩 `mode`/`profile`/`config`/`session`/`backend`/`discovery`/`event_bus`/`event_stream`/`memory_layers`/`hook_system`/`tool_registry`/`sub_agent_depth`/`evolution`；`ctx.loop` 零残留。 |
| P2-a | 已完成 | 新增 `native/crates/encre-core/src/tool_ledger.rs`：`tool_budget_plan`（每结果上限 + 块内自老到新聚合裁剪）与会话/工具账本；PyO3 四个绑定；`tool_output_store.py` 退为调用方，Python 裁剪算法已删除。 |
| P2-b | 已完成 | `desktop/build.js` 不再自行 `cargo build`（唯一编译者为 `build.py`）；`ea-cwh.__version__` 读包元数据；`regen_catalog.py` 拒绝空索引；`setSlot` 槽位/锚点/kind 校验与 `build`/`verify` 共用一套契约扫描；`verify` 增 manifest schema、权限词表、wheel 摘要与入口探针；`publish` 上传前重跑同一组门禁。 |

### 执行期间纠正的三处初稿失实

1. **密钥来源**：`crypto.ts` 已通过 `readKeyWrapMaterial()` 从主进程取密钥材料，无需改动。
2. **记忆合并**：`memdir/system.py`（文件层 facade）与 `memdir/layers.py`（图谱 store）是上下层，不合并。
3. **自进化范围**：`ownership.md` 已标 done 的项不重做，只补 evolution 域账本与用户画像/session 深读。

### 执行期间补充修复

- `core/encre/gateway/platforms/base.py` 存在两个同名 `validate_media_delivery_path`，第二个（无 deny-list）覆盖了安全版本，属既有安全缺陷；已删除弱版本，保留带系统路径与凭据保护的单一定义。

### 遗留（明确不做的两项）

1. `native/crates/encre-core/src/permission.rs` 的 `permission_set_mode` 保留：Rust 内部测试仍在使用，删除需同步改测试；Python 侧已无调用方，决策链不再读取全局模式槽，因此不构成第二套决策。
2. `publish` 的签名环节：见 4.5 第 4 条。

***

## 6. 委派策略

**可以委派**

* 机械迁移：删除某个 Python 决策层并替换为单一调用点。
* 单文件重写：已有明确设计、边界清晰的文件。
* 文档同步：`AGENTS/*.md` 按已完成的改动更新。
* 残留扫描与报告：`rg` 全仓扫描旧符号并输出清单。

**不可委派**

* 跨层契约设计（子代理之间会互相冲突）。
* 最终编译与验收（必须主线统一执行，否则无人对 0 warning 负责）。
* 权限链顺序这类安全相关决策。

**并行规则**

* 一个子代理只拥有一组文件，文件所有权不重叠。
* 同一批不同时并行写同一文件。
* 子代理返回“改了哪些文件、为什么、残留风险”，主线立即编译验证。
* 建议并行度 2，超过后冲突成本高于收益。

***

## 7. 风险与回滚

| 风险                                | 缓解                                        |
| --------------------------------- | ----------------------------------------- |
| 权限规则下沉后行为变化（原有 `allow` 规则不再越过黑名单） | 视为安全修复，在 CHANGELOG 明示                     |
| TLS 证书自签导致首次连接失败                  | 首启生成并固定指纹，失败时明确告警而非静默降级                   |
| 自进化合并影响既有记忆文件格式                   | 保留读兼容，写入统一到新 facade，不删除旧文件                |
| 编译警告引入                            | 每批结束 `cargo check` 全量确认，不使用 `#[allow]` 掩盖 |
