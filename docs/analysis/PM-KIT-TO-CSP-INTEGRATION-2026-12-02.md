# pm-kit → CSP 集成分析与改进方案

> 分析日期：2026-12-02  
> 分析来源：`pm-kit` (git@github.com:wenhui426/pm-kit.git) vs `code-skills-package` (CSP v0.12.0)  
> 结论：pm-kit 的架构模式可直接提升 CSP 产品规划链路的 10+ 个能力维度

---

## 一、两项目定位对比

| 维度 | pm-kit | CSP |
|------|--------|-----|
| **定位** | PM 工作统一调度入口（需求→原型→评审） | 全栈技能操作系统（00→07 研发全链路） |
| **覆盖范围** | 产品管理（PRD/交互/原型/评审） | 软件工程全生命周期（知识中枢→发布→复盘） |
| **入口模式** | 单 SKILL.md + capabilities/registry.json | 五层路由（L0 router → L4 runtime） |
| **扩展方式** | catalog/（场景/组件/模板/案例） | packages/ 目录 + skill 注册 |
| **上下文管理** | 跨轮协议（项目/任务/轮次三级） | lifecycle-state.json + manifest.json |
| **编排引擎** | 动态编排（目标→能力反推） | 固定 phases 流水线（Phase 1→14） |
| **质量体系** | 通用门禁 + 专项检查（按模式选） | Phase 7/8 审视收敛 + 各阶段门控 |
| **深度** | 产品管理的深度（13 维 PRD 审查） | 工程链路的广度（711 个 entries） |

**互补性**：CSP 广度有余但产品管理深度不足（PRD 段只有规划级骨架）；pm-kit 产品段深度极强但缺少技术 Spec、任务拆解、工程管理。两者在"产品规划→技术实施"的交接面上天然互补。

---

## 二、pm-kit 的 10 个核心架构创新

### 1. 能力注册表（Capability Registry）——最大的架构创新

pm-kit 将"能力"抽象为一个可插拔的注册表 `capabilities/registry.json`：

```json
{
  "id": "write-prd",
  "kind": "internal-procedure",
  "resource_base": ".",
  "instruction": "references/prd-workflow.md",
  "when": "用户需要日常 PRD、需求修订或 PRD 审查",
  "accepts": ["已确认的范围与规则"],
  "produces": ["PRD 或修订记录"]
}
```

**CSP 现状**：CSP 通过 5 层路由 + `SKILL.md` frontmatter 注册技能，但没有 pm-kit 的 `when/accepts/produces` 三段式交接契约。

**集成价值**：CSP 的 `000-product-planning_csp.md` 已内嵌了一个固定的 14 步流水线，但缺少能力级别的交接契约。引入 pm-kit 的注册表模式可以让产品规划阶段的能力可插拔——新增一种产品能力（如竞品分析）不需要改整个规划 prompt。

### 2. 动态编排引擎（Workflow Engine）

pm-kit 的核心调度哲学是"从目标产物反推最短路径"，而非"按固定阶段列表顺序执行"。

**CSP 现状**：`000-product-planning_csp.md` 是 58K 的固定顺序流水线（Phase 1→14），即使某些阶段不需要也要"显式跳过"。

**集成价值**：将 pm-kit 的编排引擎概念引入 CSP 的产品规划阶段——Phase 选择基于输入成熟度和目标产物，而非按固定列表跑。例如"已有确认版 PRD 时，直接进入 Phase 10 设计衔接到 Phase 13 Spec"。

### 3. 内嵌模块（Bundled Modules）——自包含深度能力

pm-kit 的 4 个模块（make-prd、prd-html、html-prd、flowchart-diagram）各自包含完整的：

```
module/
├── procedure.md        # 执行说明
├── README.md           # 人读文档
├── assets/             # 模板/骨架
├── references/         # 分期细节
├── design-specs/       # 设计规范库
├── scripts/            # 可执行工具
└── evals/              # 评测用例
```

**CSP 现状**：CSP 的 skills 分散在 `packages/csp-code/` 下按层组织，但缺少像 pm-kit 模块这样"procedure + assets + scripts + evals 自包含"的打包。

**集成价值**：为 CSP 的复杂工作流（如 Phase 10 设计衔接 → 8 面 Spec）引入 pm-kit 的模块模式——把 `csp-html-prototype`、`csp-flow-web`、`csp-frontend-design` 打包为 `modules/csp-design-handoff/` 自包含模块。

### 4. 可扩展资源系统（Catalog）

pm-kit 的四类资源（场景/组件库/模板/案例）+ built-in/local 分离 + 继承（extends）+ 生命周期（draft→reviewed→active→deprecated）是精心设计的扩展点。

**CSP 现状**：CSP 有 `shared/templates/`、`shared/references/` 但没有 pm-kit 的结构化资源清单、触发词匹配、优先级覆盖规则。

**集成价值**：在 CSP 的 `.csp/` 下建立 `.csp/catalog/` 扩展点，借鉴 pm-kit 的资源管理——让团队可以在不修改 skill 源码的情况下叠加行业场景、设计规范和交付模板。

### 5. 跨轮协议（Cross-round Protocol）——最值得借鉴的上下文管理

pm-kit 的三级上下文管理令人印象深刻：

```
pm-kit-output/<project-id>/
├── project.json           # 项目身份 + 基线版本
├── business-rules.json    # 带版本/来源/确认状态的规则
├── artifact-index.json    # 产物依赖 + freshness 检查
└── tasks/<task-id>/
    ├── task.json           # 任务目标 + 断点 + 待决
    ├── business-rules.json # 任务级规则（不污染项目）
    └── runs/<run-id>.json  # 每轮输入/执行/检查/断点
```

关键创新：
- **两级规则**：项目级（跨任务共享，变更需确认）+ 任务级（任务私有，不自动共享）
- **产物 freshness**：依赖的规则/上游产物变更 → 自动标记 `needs_review`
- **规则溯源**：每条规则带 `source`（用户/材料/观察）、`kind`（requirement/observation/assumption）
- **记录数据契约**：JSON Schema + Python 校验脚本，机器可检查

**CSP 现状**：CSP 有 `lifecycle-state.json`（阶段推进）+ `manifest.json`（产物索引），但缺少：
- 业务规则带版本/来源追踪
- 产物 freshness（依赖过时自动检测）
- 任务级别的上下文隔离
- 规则变更的冲击分析

**集成价值**：这是 pm-kit 对 CSP 最有价值的贡献——将跨轮协议的概念引入 `.csp/governance/` 层：

```diff
.csp/
  ├── AGENTS.md
  ├── manifest.json                    # 现有（产物索引）
  ├── lifecycle-state.json             # 现有（阶段状态）
+ ├── business-rules.json              # ← NEW：带版本/来源的规则
+ ├── governance/
+ │   ├── project.json                 # ← NEW：项目身份+基线
+ │   └── record-contract.schema.json  # ← NEW：记录格式契约
+ ├── tasks/<task-id>/
+ │   ├── task.json                    # ← NEW：任务断点+待决
+ │   └── runs/<run-id>.json           # ← NEW：轮次记录
```

### 6. 13 维 PRD 质量审查——CSP 当前最大的能力缺口

pm-kit 的 `make-prd` Step 3 有 13 个维度的 PRD 审查：

| # | 维度 | CSP 映射 |
|---|------|---------|
| 01 | 业务分析与场景 | 部分覆盖（Phase 3 调研） |
| 02 | 定位与商业分析 | 部分覆盖（Phase 5 战略） |
| 03 | MVP 策略与演进 | 部分覆盖（Phase 6 路线图） |
| 04 | 架构设计质量 | 部分覆盖（Phase 8 收敛） |
| 05 | 数据建模质量 | 无 |
| 06 | 流程与角色设计 | 部分覆盖（Phase 10 设计） |
| 07 | 交互设计质量 | 部分覆盖（Phase 10 设计） |
| 08 | 异常处理与健壮性 | 无 |
| 09 | 数据埋点 | 无 |
| 10 | 运营与效果跟踪 | 无 |
| 11 | 文档结构完整性 | 部分覆盖（门控） |
| 12 | 产品定型适配 | 无 |
| 13 | AI 功能设计（按需） | 无 |

**CSP 缺口**：Phase 7（集成审视）只有 7 维宏观裁决，Phase 8（收敛审查）只有 4 维架构审视。缺少对 PRD 本身的逐维质量审查。

### 7. 决策门禁（Decision Gates）

pm-kit 有结构化的决策门禁格式：
- 2-3 个互斥方案
- 每个方案的交付结果+限制+影响
- 推荐方案+理由
- 决策记录（代价高/难逆转的写入跨轮记录）

**CSP 现状**：CSP 有"自决策授权"声明但缺少面向用户的决策呈现格式。

### 8. 任务模式与执行深度

pm-kit 的 rapid/standard/strict 三种深度 + 12 种任务模式 + 模式组合比 CSP 的"跳过/执行"二元选择更灵活。

### 9. 原型生成体系（prd-html）

pm-kit 的 `prd-html` 模块有系统化的原型生成规则：
- MD 是唯一事实源，HTML 是派生产物
- 设计规范选型门禁（每次必确认）
- 生成前门禁（规范门/导航门/工程门）
- 每页验收清单（8 条）
- 状态矩阵（loading/empty/error/success/disabled/edge）

**CSP 现状**：Phase 10 有设计技能列表但缺少像 pm-kit 这样的系统化原型生成流程。

### 10. 流程图生成（flowchart-diagram）

pm-kit 的 `flowchart-diagram` 模块可以直接生成 `.drawio` + SVG HTML + PNG——这是 CSP 当前不直接支持的能力。

---

## 三、具体集成计划（按优先级）

### Tier 1：高价值快赢（立即实施，改动小，收益大）

#### 1.1 增强 `000-product-planning_csp.md` 的阶段编排

**改什么**：在 Phase 选择中加入 pm-kit 的动态编排逻辑

```diff
# 在 Phase 1 之后插入编排决策逻辑

+ ### Phase 1.5：编排决策（借鉴 pm-kit workflow-engine.md）
+ 
+ 基于探测结果选择路径，而非固定跑全链：
+ 
+ | 输入成熟度 | 已有产物 | 编排路径 |
+ |-----------|---------|---------|
+ | 模糊想法 | 无 | Phase 3→5→6→11→13→14 |
+ | 已有确认 PRD | 完整 PRD | Phase 10→13→14（跳过调研/战略/路线图） |
+ | 已有上线产品 | 线上用户+数据 | Phase 2→9→6→11→13→14（增量规划） |
+ | 只做竞品分析 | 无 | Phase 3→4（不进入战略/路线图） |
```

#### 1.2 引入能力交接契约

**改什么**：为每个 Phase 添加 pm-kit 风格的 `accepts/produces` 契约

```diff
# 在每个 Phase 标题下添加契约声明

### Phase 3：市场调研与竞品分析
+ **accepts**: ["产品名/赛道描述", "可选的竞品截图/HTML/文档"]
+ **produces**: ["MARKET-RESEARCH-{date}.md（五面+七视角）"]
+ **when**: "用户需要竞品调研、产品拆解、对标比较"
```

#### 1.3 创建新的 CSP skill：PRD 质量审查

**新建**：`packages/csp-code/csp-workflow/skills/csp-prd-quality-review/`

从 pm-kit 的 `make-prd` Step 3 中提取 13 维审查清单，创建独立可调用的技能。

**触发时机**：Phase 11 PRD SPEC 产出后自动调用。

#### 1.4 创建新的 CSP skill：从 HTML 反向 PRD

**新建**：`packages/csp-code/csp-workflow/skills/csp-html-prd/`

借鉴 pm-kit 的 `html-prd` 模块（modules/html-prd/procedure.md），创建反向工程能力。

**触发时机**：棕地项目需要理解已有页面时。

### Tier 2：结构增强（中等改动，架构级改进）

#### 2.1 增强上下文管理：规则版本化 + 产物 freshness

**改什么**：扩展 `.csp/` 的治理层

在 `00-knowledge-hub.md` 中增加：

```diff
+ ### Phase 5.8：规则版本化初始化（借鉴 pm-kit cross-round-protocol.md）
+ 
+ #### 业务规则记录 → `.csp/business-rules.json`
+ 每条规则含：
+ - rule_id + revision（递增版本）
+ - kind：requirement | observation | assumption
+ - source：来源 + 确认状态 + 确认人
+ - supersedes：替代关系
+ 
+ #### 产物 freshness → manifest.json 扩展
+ 每个 manifest item 增加 freshness 字段：
+ - current：依据有效
+ - needs_review：依赖的规则/上游产物已变更
```

#### 2.2 创建可扩展资源系统

**新建**：`.csp/catalog/` 目录结构（借鉴 pm-kit catalog/）

```
.csp/catalog/
├── scenarios/              # 行业场景（如 B2B SaaS、电商后台）
├── component-libraries/    # 组件规范（如 Ant Design、shadcn）
├── templates/              # 项目模板（PRD/原型/测试计划）
├── cases/                  # 脱敏案例
├── _schemas/               # JSON Schema 定义
└── index.json              # 资源索引
```

每个资源含 `manifest.json` + 说明文件，生命周期 `draft → reviewed → active → deprecated`。

#### 2.3 引入决策门禁格式

**改什么**：在 CSP 的"自决策授权"段增加决策呈现模板

```diff
+ ## 决策门禁模板（借鉴 pm-kit decision-gates.md）
+ 
+ 当不同路径会明显改变范围/成本/结果时：
+ 
+ ### 方案 A · [名称]（推荐）
+ - 交付结果：
+ - 限制或影响：
+ 
+ ### 方案 B · [名称]
+ - 交付结果：
+ - 限制或影响：
+ 
+ 推荐：方案 A，因为……
```

### Tier 3：深度能力（大型改造，新模块）

#### 3.1 创建 CSP 设计交接模块

**新建**：`packages/csp-code/csp-patterns/modules/csp-design-handoff/`

整合 pm-kit 的 `prd-html` + `flowchart-diagram` 精华：

```
csp-design-handoff/
├── procedure.md                      # 执行说明
├── README.md
├── assets/
│   ├── 导航地图模板.md
│   ├── 页面spec模板.md
│   └── 公共规范-通用.md
├── references/
│   ├── 原型生成规范.md               # 借鉴 prototype-html.md
│   ├── 交互设计规范.md               # 借鉴 interaction-design.md
│   └── 状态矩阵模板.md
├── design-specs/
│   ├── index.md
│   ├── 后台-通用.md
│   └── APP-通用.md
├── scripts/
│   ├── render_bpmn_html.py
│   └── bpmn_to_png.py
└── evals/
    └── evals.json
```

#### 3.2 增强 `01-prd.md` 为完整 PRD 流水线

**改什么**：将 pm-kit 的 `make-prd` 六步流程融入 `01-prd.md`

```diff
# 01-prd.md 重构方案

+ ## STEP 0 开工确认
+ - 生成目录/输入材料盘点/起点状态/用途确认/迭代版本号
+ 
+ ## STEP 1 产品规划（原内容 + 冻结确认）
+ ## STEP 2 PRD 生成（骨架 + 逐模块确认）
+ ## STEP 3 13维质量审查（← NEW：借鉴 make-prd Step 3）
+ ## STEP 4 修订闭环（问题→修改→复查）
+ ## STEP 5 收尾交付
```

#### 3.3 创建竞品分析专用 prompt

**新建**：`prompts/08-competitor-analysis.md`（借鉴 pm-kit competitor-analysis.md）

三类分析路径：
- 材料对比（给定截图/HTML/文档）
- 公开调研（产品名/赛道）
- 深度拆解（系统评审）

---

## 四、可直接移植的具体文件

以下 pm-kit 文件可经脱敏/改写后直接移植到 CSP：

| pm-kit 源文件 | 目标 CSP 位置 | 移植方式 | 改动量 |
|-------------|-------------|---------|--------|
| `references/competitor-analysis.md` | `prompts/08-competitor-analysis.md` | 新建 prompt，去掉 pm-kit 内部引用 | 中 |
| `references/interaction-design.md` | 融入 `prompts/000-product-planning_csp.md` Phase 10 | 扩充设计衔接段 | 大 |
| `references/prototype-html.md` | 同上 Phase 10 | 扩充原型规范段 | 大 |
| `references/review-validation.md` | 融入 Phase 7/8 审视段 | 扩充审查维度 | 中 |
| `references/task-modes.md` | 融入本文档"任务模式"段 | 新增执行深度段 | 小 |
| `references/decision-gates.md` | 融入"自决策授权"段 | 新增决策模板 | 小 |
| `references/cross-round-protocol.md` | 融入 `.csp/` 治理层 | 增强 manifest/lifecycle | 大 |
| `references/record-contract.md` | `shared/references/record-contract.md` | 新建治理参考 | 中 |
| `references/delivery-standards.md` | 融入 Phase 11/13/14 门控段 | 统一交付标准 | 小 |
| `references/workflow-engine.md` | 融入 Phase 1.5 编排决策段 | 新增编排逻辑 | 中 |
| `modules/flowchart-diagram/scripts/` | `packages/csp-code/csp-patterns/modules/csp-design-handoff/scripts/` | 直接移植+适配 | 中 |
| `catalog/` 结构 | `.csp/catalog/` | 创建扩展目录结构 | 大 |
| `capabilities/registry.json` 模式 | 融入 `000-product-planning_csp.md` 结构 | 不移植文件，移植模式 | 概念 |
| `evals/evals.json` 模式 | `shared/references/eval-schema.md` | 创建 CSP 的评测参考 | 中 |

---

## 五、CSP 应保持的优势（不被 pm-kit 方案替代的）

| CSP 独有能力 | 理由 |
|-------------|------|
| 五层路由架构（L0-L4） | 覆盖全链路，pm-kit 只做 PM 段 |
| `.csp/` vs `docs/` 边界 | 清晰分开 agent 消费和人类消费 |
| Phase 13 八面 Spec | pm-kit 缺技术 Spec 层 |
| Phase 14 任务 DAG | pm-kit 缺工程拆解层 |
| 00→07 全链路闭环 | pm-kit 停在 PRD+原型 |
| Agent 团队范式 | pm-kit 不涉及多 agent 编排 |
| knowledge-hub 初始化 | pm-kit 缺知识中枢概念 |
| 构建/验证 pipeline | pm-kit 缺工程构建链 |
| 06 verify-ship 流程 | pm-kit 缺发布管理 |
| 07 复盘闭环 | pm-kit 缺复盘→回流循环 |

---

## 六、实施优先级路线图

```
Phase 1（本周）                Phase 2（下周）              Phase 3（长期）
─────────────                  ─────────────                ─────────────
Tier 1 快赢                    Tier 2 结构增强              Tier 3 深度能力
│                              │                            │
├─ 1.1 编排决策逻辑            ├─ 2.1 规则版本化            ├─ 3.1 设计交接模块
├─ 1.2 能力交接契约            ├─ 2.2 资源扩展系统          ├─ 3.2 完整 PRD 流水线
├─ 1.3 PRD 质量审查 skill      ├─ 2.3 决策门禁格式          └─ 3.3 竞品分析 prompt
└─ 1.4 HTML 反向 PRD skill     │
                               │
改动量: ~500 行 diff           改动量: ~2000 行 diff          改动量: ~5000 行 diff
影响面: 1 个 prompt + 2 个 skill 影响面: 2 个 prompt + 治理层  影响面: 3+ 个 prompt + 新模块
```

---

## 七、缺口与待确认

- [ ] pm-kit 的 `catalog/_schemas/` 需要适配为 CSP 的 schema 格式（CSP 用 YAML frontmatter，pm-kit 用 JSON Schema）
- [ ] pm-kit 的 Python 脚本（catalog_manager.py, validate_records.py）移植到 CSP 需确认 CSP 的 Node.js 环境偏好的处理方式
- [ ] pm-kit 的 `prd-html` 设计规范库（后台-通用/APP-通用）移植到 CSP 需补充 Web 端规范
- [ ] pm-kit 的 `html-prd` 单文件评审版脚本需要适配 CSP 的构建工具链
- [TBD] 是否在 CSP 的 `packages/` 中新增 `csp-pm/` 包专门承接 PM 能力

---

## 八、结论

pm-kit 是 CSP 在"产品管理段"的理想补充。两者架构理念高度一致（能力注册、渐进加载、扩展点设计），但互补性极强：

- **CSP 给了广度**（全链路 00→07），**pm-kit 给了深度**（产品管理的 13 维审视/跨轮上下文/原型体系）
- **整合路径清晰**：先做 Tier 1 快赢（改动小、收益大），再推进 Tier 2 结构增强，最后完成 Tier 3 深度模块
- **核心收获**：pm-kit 的三个最有价值的模式——① 能力注册表 + 交接契约、② 跨轮协议（规则版本化 + 产物 freshness）、③ 内嵌模块（procedure + assets + scripts + evals 自包含）——值得融入 CSP 的核心架构