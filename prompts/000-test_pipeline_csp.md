使用 CSP 测试能力完成全链路测试——从 PRD/Spec 提取测试依据，到设计用例，到分层实施，到质量门控，产出可直接嵌入 `[[prompts/000-develop_pipeline_csp.md]]` 06 质量门控的测试证据。

> 测试回答"代码做对了吗"——验证功能是否符合 Spec。产品方向/设计逻辑/用户体验的审查不在本文档范围，请使用 `[[prompts/000-product-review_csp.md]]`。

## 测试全流程

```
Spec 可测试性点 + 前端 API 调用 ──→ T0 框架检测与预检（Build + 契约检查 + 模式完整性）
                                       │  Lint/TypeCheck/Build + 前后端路由匹配 + 兄弟模块对称
                                       ↓
                          ┌─── 测试依据提取（TB）: Spec + 代码事实双重来源
                          │
                          ↓
                          ┌─── 用例设计（TD）: 7 种技术
                          │
                          ↓
                          ┌─── 单元测试（TU）: 业务逻辑/纯函数
                          ├─── API/集成测试（TI）: 接口契约/跨服务
                          ├─── E2E 测试（TE）: 关键用户旅程
                          ├─── 视觉回归（TV）: UI 一致性
                          ├─── 性能测试（TP）: 负载/压力
                          ├─── 安全测试（TSEC）: 鉴权/注入/越权
                          └─── 专项测试: 无障碍/国际化/混沌/模糊
                                          │
                                          ↓
                                    质量门控（TQ） ──→ 上线验证
```

---

## Phase T0：环境探活与框架构建预检（Pre-Flight）

> 强约束：在任何测试用例执行之前，必须确认项目可以构建。测试框架不是编译错误发现工具——把"代码能否构建"的验证交给 build 命令，把"功能是否符合 Spec"的验证留给测试。

### T0.1 技术栈识别与构建命令定位

按 `package.json` / `Cargo.toml` / `go.mod` / `pom.xml` 等 manifest 文件识别项目技术栈，定位实际构建命令：

| 检测信号 | 框架/工具 | **真实验证命令** |
|---------|----------|----------------|
| `package.json` 含 `next` | Next.js | `next build` |
| `package.json` 含 `vite`（非 `vitest` only） | Vite (React/Vue/Svelte) | `vite build` |
| `package.json` 含 `@remix-run/dev` | Remix | `remix build` |
| `package.json` 含 `nuxt` | Nuxt | `nuxt build` |
| `package.json` 含 `@angular/cli` | Angular | `ng build` |
| `package.json` 含 `astro` | Astro | `astro build` |
| `package.json` 含 `@sveltejs/kit` | SvelteKit | `vite build` |
| `package.json` 含 `react-scripts` | CRA | `react-scripts build` |
| 仅 TypeScript，无框架依赖 | 纯 TS 项目 | `tsc --noEmit` |
| 无 TS，纯 JS | 纯 JS 项目 | Node 语法解析或项目约定构建命令 |
| 非 Node 项目 | Python/Go/Rust/Java | 按 G-13 对应命令（`mypy` / `go build` / `cargo check` / `mvn compile`） |

### T0.2 框架项目构建强制规则 🔴

**带框架的前端项目：`tsc --noEmit` exit 0 ≠ 项目可构建。**

`tsc` 只做类型检查，不验证以下任一项，但框架 build 会全部覆盖：

| 编译维度 | `tsc --noEmit` | 框架 build |
|---------|:---:|:---:|
| TypeScript 类型 | ✅ | ✅ |
| 模块 resolve（`@/components/ui/button` 是否存在） | ❌ | ✅ |
| CSS/样式编译（PostCSS / Tailwind / Sass parse / `@import` resolve） | ❌ | ✅ |
| 资源引用（图片/字体/JSON 路径） | ❌ | ✅ |
| 框架编译管线（JSX transform / Svelte compile / Vue SFC） | ❌ | ✅ |
| 代码分割 & 动态 import | ❌ | ✅ |
| 环境变量/构建时替换 | ❌ | ✅ |

**因此：带框架的前端项目必须以框架自身的 build 命令作为测试前置验证，严禁以 `tsc --noEmit` 替代。**

### T0.3 预检清单（全部通过 → 进测试）

| # | 检查项 | 验证方式 | 通过标准 |
|---|--------|---------|---------|
| T0-1 | Lint | 项目 lint 命令 | exit 0 |
| T0-2 | 类型检查 | `tsc --noEmit` / `mypy` / … | exit 0 |
| T0-3 | **框架 Build**（有框架时） | `next build` / `vite build` / … | exit 0，无 error |
| T0-4 | **纯 TS/JS Build**（无框架时） | `tsc --noEmit` 或项目约定 build 命令 | exit 0 |
| T0-5 | 测试基建健康 | `pytest --collect-only` / `vitest run --reporter=json` | 测试框架可正常加载，conftest/fixture/mock 不断裂 |
| T0-6 | **前后端 API 契约存在性** 🔴 | 扫描前端 API 调用（fetch/axios/useQuery/useMutation）→ 提取 HTTP method + path → 对比后端已注册路由。前端调用但后端无路由 → BLOCKED | 前端调用 100% 能在后端找到匹配路由 |
| T0-7 | **API 响应 Schema 一致性** 🔴 | 扫描前端 API 响应类型定义（TypeScript interface/type）→ 提取字段名和类型 → 对比后端实际响应体（OpenAPI schema / 路由 handler 返回的 model/dict/serializer）。字段名不一致 → BLOCKED | 前端期望的字段 100% 能在后端响应中找到，且类型兼容 |
| T0-8 | **前后端权限逻辑一致性** | 提取前端 auth guard / role check 逻辑 → 提取后端 permission decorator / dependency → 对比角色集和提升规则。逻辑不对称 → BLOCKED | 前后端对同一角色有相同的权限判断结果 |
| T0-9 | **文件大小预算 🔴** | `wc -l` 检查所有 .py/.ts/.tsx/.go 文件，超过 500 行 → BLOCKED（拆分为多个文件后重检）。纯配置/声明式文件例外 | 零 God Module（>500 行逻辑文件） |
| T0-10 | **分层架构检查 🔴** | 扫描 transport/handler 层文件的 import → 直接导入 domain 模块而无 service 中间层 → BLOCKED | Handler → Service → Domain 三层分明 |
| T0-11 | **配置 Fail-Loud** | 扫描 `bare except: pass`（不含 `raise`/`logger.error` 的 `except Exception`）→ BLOCKED。配置文件加载路径失败静默返回默认值 → BLOCKED | 关键配置缺失 → 系统拒绝启动而非降级 |
| T0-12 | **有状态组件持久化审计** | 扫描新增 scheduler/cache/queue/session 组件 → 检查是否有持久化策略文档 → 无文档 → WARNING（需注明重启容忍度） | 每个有状态组件有明确的持久化或容忍说明 |
| T0-13 | **可观测性默认开启** | 扫描新增 API 端点/后台任务/定时任务 → 至少一条结构化日志 → 无日志 → WARNING | 新增运行时路径 100% 有结构化日志 |
| T0-14 | **版本一致性 🔴** | `tag - lifecycle-state - AGENTS.md - CHANGELOG` 四项版本号交叉验证。不一致 → BLOCKED | 所有版本记录指向同一版本 |
| T0-15 | **索引完整性** | 扫描 modules/ tasks/ 目录 vs INDEX.md / TASK-INDEX.md 条目。孤儿条目 → BLOCKED | 零孤儿模块/任务 |
| T0-16 | **文档归档滞后** | 检查 specs/ tasks/ 目录中当前版本以下的未归档版本数。>3 → BLOCKED | 至多 3 个活跃版本目录 |
| T0-17 | **构建产物卫生** | 检查 .gitignore 覆盖所有缓存目录 + staged diff 中无缓存文件。未覆盖 → BLOCKED | 零构建缓存进入仓库 |

**任一项不通过 → BLOCKED，不进 TB。** 测试不应在"代码无法构建"的状态下运行。

### T0.4 前后端 API 契约存在性检查（T0-6 详解）🔴

> 这是整个测试 Pipeline 中唯一不依赖 Spec 的跨层验证——代码本身就是契约。前端代码中的 API 调用是事实上的需求，不依赖 Spec 是否完整。

**为什么必须做**（来自复盘——`POST /jobs` 前端调用但后端没有路由，`GET /hot-radar/merged` 端点完全缺失，所有基于 Spec 的测试都漏掉）：

- TB 测试依据从 Spec 提取 → Spec 不完整则用例不完整
- TI API 测试按 Spec 列出的端点测 → 没列出的端点不会被测
- TE E2E 测试只覆盖关键用户路径 → 非关键路径的 API 调用可能被跳过
- **唯一不受 Spec 完整性影响的就是代码本身的 API 调用**

**执行方式**：

```
Step 1: 扫描前端 — 提取所有 API 调用
  模式匹配（语言无关，匹配 HTTP method + path）：
  - fetch('/api/v1/news_radar/jobs', { method: 'POST' })
  - axios.post('/api/v1/news_radar/jobs', ...)
  - useMutation({ mutationFn: () => api.post('/api/v1/news_radar/jobs') })
  - apiClient.post('/api/v1/news_radar/jobs', ...)
  - $.post('/api/v1/news_radar/jobs', ...)
  - useQuery({ queryKey: ['hotRadar'], queryFn: () => get('/api/v1/topic/hot-radar/merged') })
  输出: [{method: "POST", path: "/api/v1/news_radar/jobs", file: "frontend/.../NewsRadar.tsx", line: 42}, ...]

Step 2: 扫描后端 — 提取所有已注册路由
  模式匹配（框架无关）：
  - FastAPI: @router.post("/jobs") / app.include_router(news_radar.router, prefix="/api/v1/news_radar")
  - Express: app.post("/api/v1/news_radar/jobs", ...)
  - Flask: @app.route("/api/v1/news_radar/jobs", methods=["POST"])
  - Next.js: export async function POST() / route.ts
  输出: [{method: "POST", path: "/api/v1/news_radar/jobs", file: "backend/.../news_radar.py", line: 67}, ...]

Step 3: Diff → 前端调用匹配后端路由
  - 完整 path 匹配: /api/v1/news_radar/jobs POST ↔ @router.post("/jobs") + prefix="/api/v1/news_radar"
  - 参数化路径匹配: /api/v1/news_radar/jobs/{job_id} GET ↔ @router.get("/jobs/{job_id}")
  - 前端调用了但后端无匹配路由 → BLOCKED（证据：前端文件:行号）
  - 后端有路由但前端无调用 → WARNING（可能为死代码、定时任务、或外部调用，需标注用途）
```

**输出**：`.csp/artifacts/verify/api-contract-check-{version}.md`（命中/缺失/WARNING 三列 + 证据定位）

**反例（复盘实证）**：
```
前端调用                         后端路由状态          检查结果
POST /api/v1/news_radar/jobs    → 无匹配路由          BLOCKED（缺失 POST）
GET  /hot-radar/merged          → 无匹配路由          BLOCKED（端点完全未注册）
```

不依赖 Spec 的跨层验证——即使 Spec 漏写了端点，代码中存在的事实调用会被检查到。

### T0.5 模块模式完整性检查 🔴

> 当项目中已有模块遵循某种结构模式（如每个资源都有 POST + GET），新增模块必须匹配——不对称往往是遗漏，不是有意设计。

**为什么必须做**（来自复盘——`daily_digest.py` 和 `viral_chase.py` 都有 `POST /jobs` + `GET /jobs/{job_id}`，但 `news_radar.py` 只有 GET，漏掉了 POST）：

**执行方式**：

```
Step 1: 识别模式 — 扫描同级模块的路由集合
  同目录下的兄弟模块（如 backend/app/api/v1/*.py），提取每个模块的 HTTP method 集合：
  daily_digest.py → {POST /jobs, GET /jobs/{job_id}}
  viral_chase.py  → {POST /jobs, GET /jobs/{job_id}}
  news_radar.py   → {GET /jobs/{job_id}}        ← 模式不对称

Step 2: 判断模式类型
  - CRUD 完整型: 资源有 POST + GET + PUT/PATCH + DELETE → 新资源缺任一种 → BLOCKED
  - 读写型:     资源有 POST + GET → 新资源缺 POST 或 GET → BLOCKED
  - 只读型:     资源只有 GET → 新资源多了 POST → 核实是否为有意扩展

Step 3: 裁决
  - 缺失的 method 在前端有调用 → BLOCKED（证据：前端调用文件:行号）
  - 缺失的 method 在前端无调用 → WARNING（可能是有意只读设计，需在 Spec 中注明原因）
```

**反例（复盘实证）**：
```
兄弟模块方法集合对比：
  daily_digest.py: {POST, GET}  ← 模式基准
  viral_chase.py:  {POST, GET}  ← 模式匹配
  news_radar.py:   {GET}        ← 🔴 缺 POST — 但前端确实调用了 POST
→ 如果 Pipeline 在 T0 阶段检查过模式对称性，开发阶段就能发现遗漏
```

**输出**：`.csp/artifacts/verify/module-pattern-check-{version}.md`（同级模块方法矩阵 + 偏离项 + 裁决）

### T0.6 API 响应 Schema 一致性检查（T0-7 详解）🔴

> 端点存在（T0-6 pass）+ HTTP method 匹配 ≠ 前端能正确消费响应。字段名不一致导致 `undefined.toFixed()` 这类运行时崩溃——tsc 和 build 都通过，只有真实请求才暴露。

**为什么必须做**（来自复盘——前端 `TitleScore` 接口定义 `overall_score: number`，但后端实际返回 `{ total: 85.5, ... }`。`score.overall_score.toFixed(1)` → `undefined.toFixed(1)` → TypeError。T0-6 确认了端点存在，但没确认字段名一致）：

**执行方式**：

```
Step 1: 从后端提取响应 Schema
  三种来源，按优先级：
  (A) OpenAPI/Swagger 自动生成 → 最可靠
  (B) 路由 handler 的返回类型注解（Pydantic model / SQLAlchemy schema / TypedDict）
  (C) 静态分析 handler 中构造的返回 dict/object 的 key 集合

  输出: {
    "POST /api/v1/title-optimizer/score": {
      fields: ["total", "emotional_score", "structure_score", "hook_score", "readability_score", "issues", "suggestions"],
      types: { total: "number", emotional_score: "number", ... }
    }
  }

Step 2: 从前端提取期望的响应类型
  扫描前端中与 API 调用关联的 TypeScript 类型定义：
  - api.post<TitleScore>("/title-optimizer/score") → 提取 TitleScore 接口
  - const { data } = useQuery<TitleScore>(...) → 提取 TitleScore 接口
  - 接口所在文件的 interface/type 定义
  
  输出: {
    "POST /api/v1/title-optimizer/score": {
      fields: ["overall_score", "emotional_score", "structure_score", "readability_score", "platform"],
      types: { overall_score: "number", ... }
    }
  }

Step 3: Diff → 字段名和类型对比
  - 后端有的字段，前端没定义 → WARNING（前端可能遗漏了有用字段）
  - 前端定义了但后端不返回的字段 → BLOCKED（运行时 undefined，证据：前端文件:行号 + 后端 handler 文件:行号）
  - 同名但类型不兼容（前端期望 number，后端返回 string） → BLOCKED
```

**反例（复盘实证）**：
```
前端 TitleScore 接口:                   后端实际响应:
  overall_score: number     ←→ 无此字段   ← BLOCKED（前端访问 undefined）
  emotional_score: number   ←→ emotional_score: number  ✅
  structure_score: number   ←→ structure_score: number   ✅
  readability_score: number ←→ readability_score: number ✅
  platform: string          ←→ 无此字段   ← BLOCKED（前端访问 undefined）
  (缺失)                    ←→ total: number             ← WARNING（后端有但前端没用）
  (缺失)                    ←→ hook_score: number        ← WARNING（后端有但前端没用）
```

**运行时兜底**（即使静态检查漏了，运行时不炸）：
- API 响应消费处使用可选链：`score?.overall_score?.toFixed(1) ?? '--'`
- 或使用 zod/yup 运行时校验，校验失败 → 明确错误而非静默 undefined

### T0.7 前后端权限逻辑一致性检查（T0-8 详解）🔴

> 前后端的权限逻辑独立维护 → 逻辑漂移是必然的。当后端 deps.py 把个体 `operator` 提升为 `owner` 但前端 `effectiveRole` 只提升 `admin` 时，`operator` 用户看到的是"无权限"而不是功能。

**为什么必须做**（来自复盘——个体会员用户（无团队、角色为 operator）被前端要求"超级管理员"权限，尽管后端早已把个体 operator 当作 owner 对待。加上后端散落的 `role == "admin"` 检查遗漏 `super_admin`）：

**执行方式**：

```
Step 1: 提取前端权限边界
  扫描所有 auth guard / role check / permission hook：
  - if (role !== "admin" && role !== "super_admin") return <NoAccess />
  - requireRole(["admin", "super_admin"])
  - effectiveRole 提升逻辑（如 solo admin → super_admin）
  
  输出: {
    roles: ["admin", "super_admin"],
    elevation: { solo_admin: "super_admin" },  // 注意：缺 operator
    blocked_routes: ["/studio/admin", "/observability", ...]
  }

Step 2: 提取后端权限边界
  扫描所有 permission decorator / dependency / 硬编码 role check：
  - @require_role("admin")
  - if role == "admin"  ← 窄检查，不漏 super_admin
  - deps.get_current_user() 中的角色提升逻辑
  
  输出: {
    roles: ["owner", "admin", "super_admin"],
    elevation: { solo_admin: "owner", solo_operator: "owner" },  // 注意：有 operator
    protected_endpoints: ["GET /users", "GET /observability", ...]
  }

Step 3: 对比角色集 + 提升逻辑 + 路由-端点映射
  - 前端 elevation 缺 operator 但后端有 → BLOCKED（operator 用户在前端被挡）
  - 后端存在窄检查 `role == "admin"` 遗漏 super_admin → BLOCKED
  - 前端 blocked_routes 对应的后端 protected_endpoints 角色要求不一致 → BLOCKED
```

**反例（复盘实证）**：
```
前端 effectiveRole:            后端 deps.py:
  solo admin → super_admin       solo admin   → owner
  (solo operator 无提升)         solo operator → owner  ← 前端缺失
                                 
前端分散检查:                   后端分散检查:
  role !== "admin" &&            role == "admin"           ← 窄检查，block super_admin
  role !== "super_admin"         role == "admin"           ← 另一处同样问题

→ operator 用户：后端视为 owner，前端视为普通用户 → 被挡在管理员页面外
→ super_admin 用户：后端窄检查不识别 → 被挡在 /users 和 /observability API 外
```

**输出**：`.csp/artifacts/verify/permission-cross-check-{version}.md`（角色矩阵 + 提升规则对比 + 受影响的端点/路由 + 裁决）

---

## Phase TB：测试依据提取（Test Basis）

> **强制前置**：按 `[[workflow:csp-knowledge-hub]]` 四层入口定位项目真实的 PRD/Spec/TMS/测试根；在写用例前明确"测什么"和"凭什么判过"。读取 `.csp/findings-baseline.json` 只为理解历史违规豁免，不把它当 OPEN finding 总账。缓存指标只供参考，本次门禁须重新运行。
>
> **双重真相源**：TB 从两个方向提取测试基线——① Spec（设计意图）② T0 代码扫描结果（事实调用）。T0-6 产出的前端 API 调用清单 + T0-5 产出的模块模式偏离项 + T0-7 产出的 Schema 不一致项 + T0-8 产出的权限逻辑不对称项 → 直接补入测试范围。Spec 没写但代码调了的端点，照样进用例；Spec 写了对的字段名但代码用错了，照样进修复列表。

### TB.1 从 Spec 提取测试基线

读取 `[[prompts/000-product-planning_csp.md]]` Phase 13 的全栈 8 面 Spec。按 `.csp/AGENTS.md` 与 manifest 定位本项目实际路径，不假定硬编码目录：

从 8 面 Spec 提取测试基线：

- **功能清单**（来自 PRD §3 详细功能设计）：每个功能模块即为一个测试单元
- **AC 清单**（来自 PRD §6 验收标准）：每条 Given-When-Then 对应至少一条测试用例
- **业务规则**（来自 Spec 面 3）：每条规则对应边界/等价类用例
- **接口契约**（来自 Spec 面 1）：每个端点/请求-响应对 → 对应 ≥1 条 API 测试用例
- **数据模型**（来自 Spec 面 2）：每个 entity/字段/约束 → 对应边界值/等价类用例
- **错误场景**（来自 Spec 面 4）：每个错误码/异常路径 → 对应 negative 用例
- **状态机**（来自 Spec 面 5）：每个合法/非法迁移 → 对应状态迁移用例
- **前端交互**（来自 Spec 面 6）：每页面/每状态 → 对应 E2E + 组件测试用例
- **安全/权限**（来自 Spec 面 7）：每角色/每端点 → 对应安全测试用例
- **运维就绪**（来自 Spec 面 8）：配置检查 + DB 迁移实跑 → 对应运维验证用例

调用 `[[skill:csp-product-capability]]`（PRD→SRS）补充约束、不变量、接口契约——这些输入直接决定 API 测试和契约测试的范围。

### TB.2 识别测试关联维度

对每个 feature 从多维度分析"谁在依赖它、它依赖谁、出问题影响谁"：

| 关联类型 | 判断方法 | 测试策略 |
|---------|---------|---------|
| **纯后端功能**（无 UI 入口，仅被 API/其他服务调用） | 从 PRD/CMS 入口点判断：有 API 端点但无路由/页面入口 | 重点测 API 契约/边界/性能；不需要前端 E2E |
| **前端功能**（有 UI 入口/按钮/模块） | 有路由/页面/组件引用 | 必须做前端交互测试 + E2E + 视觉回归 |
| **前后端关联功能**（UI 触发 → API 调用 → DB 写入） | 一个用户操作跨 UI/API/DB 三层 | 跨层往返测试（UI→API→DB 状态前后一致） |
| **依赖外部服务**（第三方 API/消息队列/文件存储） | PRD §8 依赖列表 | 契约测试/Mock 测试/超时重试 |
| **共享数据/状态**（多模块读写同一实体） | 同一 DB 表/缓存 key 被多模块引用 | 并发测试/状态一致性测试 |

### TB.3 测试依据输出

产出测试依据表（每功能一行，直接作为 Phase TD 用例设计的输入）：

```
| Feature ID | 功能 | 关联 AC | 关联类型 | 关键业务规则 | 依赖 | 测试风险 |
|------------|------|---------|---------|-------------|------|---------|
| F-001      | 用户注册 | AC-01~05 | 前后端关联 | 密码 8-20 位/邮箱唯一/验证码 60s 过期 | 邮件服务 | 验证码超时边界 |
| F-002      | 数据导出 | AC-12~14 | 后端功能 | 最大 10 万行/CSV 格式/异步任务 | 对象存储 | 大文件 OOM |
```

产物：`docs/analysis/test-basis-{version}.md`（测试依据表 + 关联维度分析）。

---

## Phase TD：测试用例设计（Test Case Design）

> 从测试依据到可执行的用例，走 7 种黑盒技术系统化枚举——不靠记忆、不靠"想到的就写"。

调用 `[[skill:csp-test-case-design]]`（等价类/边界值/判定表/状态迁移/因果图/Pairwise/场景法）+ `[[skill:csp-qa-test-engineering]]`（测试金字塔分层/策略/计划）+ `[[skill:csp-test-engineer]]`（测试策略/编写/覆盖率分析）+ `[[skill:csp-test-spec]]`（TMS 每模块测试基线，从需求生成测试说明书）。

### TD.1 用例设计路由

按 feature 特征选择主技术 + 必补技术：

| 需求特征 | 主技术 | 用例量级 |
|---------|--------|---------|
| 范围/长度/日期约束 | 边界值分析 | 每输入维度 6-9 条 |
| 枚举/下拉/必填项 | 等价类划分 | 有效类合并 1-2 条 + 每无效类 1 条 |
| ≥3 条件决定一个输出 | 判定表 | 合并后 4-12 条 |
| status/state 生命周期 | 状态迁移 | 迁移数 + 非法迁移数 |
| 用户流程叙事 | 场景法 | 基本流 1 + 备选流 N + 异常流 M |

**硬约束**：
- 每条 AC 至少 1 条用例（P0/P1 的 AC 必须覆盖正常+边界+异常三类）
- 每个无效等价类单独一条用例（不可合并——合并后第一个校验短路，其余分支零覆盖）
- 每个状态迁移必须覆盖 on-switch + 非法迁移（断言"被拒绝 + 状态不变"）
- 每条用例填满 8 字段：ID/标题/前置条件/输入/步骤/预期结果/优先级/关联AC

### TD.2 前端交互用例专项

前端功能的用例必须覆盖用户实际操作路径——不只是"API 返回正确"，而是"用户在页面上点击后看到什么"：

- **按钮/操作可达性**：每个按钮/操作在何种状态下可点/不可点？hover/focus/active/disabled 各态是否正确？
- **模块间联动**：A 模块操作后 B 模块是否同步更新？不刷新页面数据是否一致？
- **前端校验 vs 后端校验**：前端校验通过但后端拒绝 → 用户看到什么？前端校验拦截但绕过 → 后端是否独立校验？
- **异步操作状态**：提交中按钮是否禁用？失败是否有可操作提示（非裸报错栈）？成功后数据是否刷新？
- **浏览器兼容**：Chrome/Firefox/Safari 核心交互是否一致？（可选，按项目要求）

### TD.3 后端功能用例专项

后端功能的用例关注接口行为而非界面：

- **API 契约**：请求参数类型/必填/默认值/边界；响应结构/状态码/错误码是否与 Spec 一致？
- **幂等性**：同一请求发送两次，结果一致且无副作用（扣款/发券类尤其关键）
- **数据完整性**：写入 DB 的数据是否完整？字段类型/长度/约束是否正确？失败是否回滚？
- **并发安全**：并发写同一数据是否产生脏数据？乐观锁/悲观锁是否正确？
- **异步任务**：任务是否被正确投递/执行/重试？失败是否有告警？

### TD.4 用例输出

- `docs/analysis/test-cases-{feature}.md`（完整用例集，表格式）
- `docs/analysis/traceability-{feature}.md`（AC 双向追溯矩阵：AC→用例 + 用例→AC）

---

## Phase TU：单元测试

> 测纯业务逻辑、数据变换、校验函数、工具方法——隔离、快速、大量。

### TU.1 单元测试策略

| 被测对象 | 技术框 | CSP Skill |
|---------|--------|-----------|
| Python 业务逻辑 | pytest | `[[skill:csp-python-testing]]` |
| TypeScript/JavaScript | Vitest/Jest | `[[skill:csp-typescript-testing]]` |
| Java | JUnit 5 + AssertJ + Mockito | `[[skill:csp-java-testing]]` |
| Go | testing + testify | `[[skill:csp-golang-testing]]` |
| C++ | GoogleTest/CTest | `[[skill:csp-cpp-testing]]` |
| Rust | cargo test | `[[skill:csp-rust-testing]]` |
| React 组件 | Testing Library | `[[skill:csp-react-testing]]` |

调用 `[[meta:csp-tdd]]` 保证先写测试再写实现。

**覆盖目标**：业务逻辑 ≥80%，纯函数/工具方法 ≥90%。

**Mock/Fake 完整性铁律**（来自复盘——2 个测试因 FakeUser 缺少 `id` 属性失败）：

| 规则 | 说明 |
|------|------|
| **Mock 必须覆盖被生产代码访问的全部属性** | 不仅是被测函数参数——还包括日志/审计/副作用中引用的字段 |
| **生产代码新增属性引用 → 同步更新所有 Mock** | `grep -rn "\.attr_name" src/` 确认有哪些位置访问了该属性 |
| **禁止用 `hasattr(obj, 'x')` 绕过 Mock 缺失** | 如果生产代码真的需要，Mock 必须提供；如果不需要，删掉生产代码中的引用 |

---

## Phase TI：API 与集成测试

> 测服务边界——API 契约、DB 交互、跨服务通信。

调用 `[[skill:csp-api-tester]]`（功能验证/性能/安全）+ `[[skill:csp-cross-layer-testing]]`（UI→API→DB 往返 traceable）+ `[[skill:csp-contract-testing]]`（跨服务契约验证）。

### TI.1 API 测试维度

| 维度 | 测什么 | 怎么判过 |
|------|--------|---------|
| **端点存在性** 🔴 | 所有已注册路由是否能被正常访问？前端调用的每个端点是否都有对应的后端路由？ | T0-6 契约检查的静态结果 + 动态探测：每个路由至少返回非 404（未认证的 401/403 算存在，404 才算缺失） |
| 功能正确性 | 有效输入→正确响应+DB 写入 | 响应结构/状态码/字段值与 Spec 一致 |
| 参数校验 | 边界/无效/缺失参数→明确错误码 | 错误码与 Spec 一致，不泄漏敏感信息 |
| 认证授权 | 无 token/过期/权限不足→401/403 | 未授权不可访问，RBAC 边界正确 |
| 数据一致性 | 操作前后 DB 状态一致 | DB 行数/字段/关联正确，失败回滚完整 |
| 幂等性 | 同请求两次→结果一致 | 无重复扣款/重复创建 |

### TI.1.1 路由全覆盖探活（Route Sweep）

> "只测 Spec 列出的端点"是 API 测试最常见的盲区——未被 Spec 记录的端点默默断裂，直到前端调用 404 才发现。

**执行**：
1. 从后端框架的 route registry 提取所有已注册路由（不是从 Spec，是从代码）
2. 对每个路由发一个合法度最低但语法正确的请求（头/参数/body 可按 Spec 补全，也可以是最小合法 payload）
3. 任何返回 404 的路由 → BLOCKED，附路由注册位置和请求证据
4. 任何返回 500 的路由 → BLOCKED，附 traceback
5. 将路由清单与 T0-6 前端调用清单交叉比对——前端调用中有但路由清单中没有的 → BLOCKED

### TI.2 跨层往返测试

对每个"前后端关联"功能，跑一次完整的 UI→API→DB 往返验证：

调用 `[[skill:csp-cross-layer-testing]]` — 在一个 traceable 的用例中串联三层断言：
1. 前端触发操作（点击/输入/提交）
2. 验证 API 响应（状态码/返回体/错误码）
3. 验证 DB 状态变化（行数/字段值/关联表/事务）

调用 `[[skill:csp-linked-test-runner]]` — 编排一个 feature 的全链路：seed DB → 驱动 UI 动作 → 验证 API → 验证 DB → 清理。

调用 `[[skill:csp-db-state-assertion]]` — 断言一个用户动作前后的 DB 状态变化（哪些行变了、变成什么），并通过 trace id 关联到 API 调用。

---

## Phase TE：端到端测试

> 测真实用户旅程——关键路径、跨页面流程、浏览器真机。

调用 `[[skill:csp-e2e-testing]]`（Playwright/Cypress/Selenium）+ `[[skill:csp-browser-testing-with-devtools]]`（Chrome DevTools 实机调试）+ `[[skill:csp-e2e-case-automation]]`（E2E 用例自动生成）。

### TE.1 E2E 测试范围

按用户影响面选择 E2E 覆盖路径：

| 路径类型 | 示例 | 覆盖要求 |
|---------|------|---------|
| 核心转化路径 | 注册→激活→首次使用→付费 | 全流程 must-pass |
| 高频操作路径 | 登录→搜索→查看→下单 | 全流程 must-pass |
| 数据变更路径 | 创建→编辑→发布→删除 | 全流程 + 每步后状态校验 |
| 异常恢复路径 | 支付失败→重试 / 网络断开→重连 | 每个异常分支 1 条 |

### TE.2 前端交互验证要点

E2E 测试必须覆盖前端真实交互——不仅仅验证"页面打开展示了"，还要验证：

- **按钮触发链路**：点击按钮 → API 调用 → 响应处理 → UI 更新，整条链完整
- **模块间数据联动**：A 页面操作 → 切换到 B 页面 → B 页面数据已更新
- **前后端校验各司其职**：前端校验拦截的给 UI 反馈、绕过前端直接调 API 的后端必须独立校验
- **状态流转可见**：loading→success→data display 或 loading→error→retry→success，用户在每个状态都有明确反馈
- **边界交互**：快速双击提交（防重复）、后退/前进（表单状态保留）、窗口失焦再回来

产物：`.csp/artifacts/verify/ui-test-report.md`（执行摘要）与 `.csp/artifacts/verify/evidence/`（截图/网络/console 证据）。项目已有 `verify/` 且 runner/CI 仍消费时先保留并登记映射，不在测试期间自动迁移。

---

## Phase TV：视觉与 UI 一致性测试

> 测 UI 是否偏离设计——截图对比、视觉回归、无障碍验证。

调用 `[[skill:csp-visual-regression]]`（截图 vs 基线 diff）+ `[[skill:csp-visual-regression-review]]`（Figma/原型 vs 实现对照）+ `[[skill:csp-visual-verdict]]`（结构化视觉 QA 裁决）+ `[[skill:csp-ui-alignment-review]]`（Figma 对齐审查）。

### TV.1 视觉测试场景

| 场景 | 触发条件 | 工具 |
|------|---------|------|
| 新页面/组件上线 | 首次实现 | 截图→存为基线 |
| UI 改动 | 修改了组件/样式/布局 | 截图→对比基线→diff |
| 设计还原验证 | Figma/原型已定稿 | 实现 vs Figma 逐像素对比 |
| 响应式断点 | 移动/平板/桌面 | 多视口截图对比 |
| 暗色模式 | 有暗色主题 | 明暗双模对比 |

---

> **结构健康与可用性审查**：代码结构/模块化/Nielsen 10 可用性/需求可追溯等维度的审查已移至 `[[prompts/000-product-review_csp.md]]`。本文档聚焦于功能测试——验证代码是否符合 Spec。

**代码结构变更时的强制验证**（非审查，是测试基建——确保改代码不破坏测试）：

- 有 DB 变更 → DB schema 对齐 + migration chain 验证
- 有新 API 端点 → 鉴权/越权 + 前端消费者检查 + OpenAPI 同步
- Agent 生成新文件（.tsx/.ts/.py/.css）→ 逐文件 import 路径 resolve + 运行框架 build（不是 tsc，见 T0）
- 样式文件变更 → 跑一次框架完整 build（不是 lint，不是 tsc——CSS parse error 在 build 时才暴露）
- 代码结构变更（模块 rename/delete/route 迁移）→ `grep -r <old_name> tests/`，断裂 import 必须同步修复

---

## Phase TP：性能与专项测试

> 测系统的非功能质量——性能、负载、稳定性、混沌。

### TP.1 性能测试

调用 `[[skill:csp-load-testing]]`（k6/Locust/JMeter）做负载测试：

- **基准测试**：建立性能基线（P50/P95/P99 响应时间、吞吐量、错误率）
- **负载测试**：预期负载下系统是否稳定？P95 是否在 SLA 内？
- **压力测试**：超过预期负载的 1.5×/2×，系统降级还是崩溃？恢复能力？
- **浸泡测试**：长时间运行，内存泄漏？连接池耗尽？

有后端时调用 `[[skill:csp-backend-performance]]` 做慢查询索引/N+1/缓存策略/连接池专项分析。
有前端时调用 `[[skill:csp-frontend-performance]]` 做 bundle 分析/代码分割/CWV 诊断。

### TP.2 专项测试矩阵

| 测试类型 | CSP Skill | 适用场景 |
|---------|-----------|---------|
| 属性测试 | `[[skill:csp-property-based-testing]]` | 纯函数/序列化/编解码/数据变换 |
| 变异测试 | `[[skill:csp-mutation-testing]]` | 单元测试质量评估——测试用例能否捕获人为注入的缺陷 |
| 模糊测试 | `[[skill:csp-fuzz-testing]]` | 解析器/文件上传/外部输入接口 |
| 混沌测试 | `[[skill:csp-chaos-testing]]` | 分布式系统/微服务——注入故障看系统行为 |
| 差分测试 | `[[skill:csp-differential-testing]]` | 多实现对比（新旧系统迁移/多版本 API） |
| 并发测试 | `[[skill:csp-concurrency-testing]]` | 多线程/多请求竞争资源/共享状态 |
| 无障碍测试 | `[[skill:csp-a11y-testing]]` | WCAG 2.2 AA——jest-axe/Cypress axe/Lighthouse |
| 国际化测试 | `[[skill:csp-i18n-testing]]` | 多语言/多时区/多币种/RTL 布局 |
| 可观测测试 | `[[skill:csp-observability-testing]]` | 断言日志/指标/链路在生产中到位 |
| DB 迁移测试 | `[[skill:csp-db-migration-testing]]` | Schema 变更正向/回滚/数据完整性/零停机 |
| AI 盲点回归 | `[[skill:csp-ai-regression-testing]]` | AI 生成代码的已知缺陷模式回归 |
| 移动设备测试 | `[[skill:csp-mobile-device-testing]]` | Android/iOS 真机 ADB/XCUITest |
| 缺陷挖掘 | `[[skill:csp-defect-mining]]` | 测试套件达到平台期时，换方法挖掘新缺陷 |
| 视觉回归（H5） | `[[skill:csp-h5-visual-testing]]` | H5/移动端批量截图验证 |

---

## Phase TSEC：安全测试

> 测系统安全边界——鉴权、注入、越权、敏感数据。

调用 `[[skill:csp-security-review]]`（鉴权/越权/注入/XSS/CSRF/敏感数据脱敏/依赖漏洞）+ `[[skill:csp-api-tester]]` 的安全测试模式（OWASP API Top 10）。

### TSEC.1 安全测试清单

| 类别 | 测试点 | 方法 |
|------|--------|------|
| 认证 | 弱密码/token 过期/会话固定/多设备登录 | 手动 + 自动化 |
| 授权 | 水平越权（访问他人数据）/垂直越权（低权限访问高权限） | 每角色每端点验证 |
| 注入 | SQL/XSS/命令/模板注入 | 自动化扫描 + 边界输入 |
| 数据保护 | 敏感数据加密存储/传输/脱敏显示/日志不泄露 | 读代码 + 读日志 |
| CSRF | 状态变更操作是否有 CSRF token | 自动化验证 |
| 依赖漏洞 | npm/pip/cargo audit | 自动化扫描 |

---

## Phase TQ：质量门控与上线验证

> 所有测试跑完后，过门控——决定能不能上线。

调用 `[[workflow:csp-verify-phase]]`（AC 验证/测试全绿）+ `[[workflow:csp-release-manager]]`（完整质量门控）+ `[[skill:csp-ultraqa]]`（QA 循环工作流：测试→验证→修复→重复直到目标达成）。

### TQ.1 质量门控矩阵

| Gate | 条件 | 不通过→ |
|------|------|---------|
| **代码门控** | Lint + TypeCheck + **框架 Build** exit 0（**HARD BLOCK — 不得跳过**）。框架项目禁止以 `tsc --noEmit` 替代 `next build` / `vite build` 等框架实际构建命令——`tsc` 不验证 CSS/模块 resolve/框架管线（详见 T0.2） | 阻塞 merge，回 05。Agent 写文件后已执行写后验证（见 develop pipeline 05 写后纪律），此处是最终确认 |
| **Tag 前置门控** | G-11: 五项全绿（ruff + mypy + pytest + vitest + tsc）→ 允许 `git tag -a` | 任一项 non-zero → BLOCKED，修到全绿再 tag。V-03: 每条声明的 exit code 必须附带证据 |
| **双真相源对账** | V-01: git tag ↔ lifecycle-state 交叉验证 | tag 存在 + state 未 done → 以 tag 为准回写；state done + tag 不存在 → BLOCKED |
| **产物完整性** | V-02: .csp/specs/{version}/ + .csp/tasks/{version}/ + gate 证据非空 | 空目录 → BLOCKED，回对应阶段补齐 |
| **单元测试门控** | 业务逻辑 ≥80%，工具函数 ≥90%，exit 0 | 阻塞 merge，补测 |
| **API 测试门控** | 全部端点覆盖 + 边界/错误码/幂等 exit 0 | 阻塞 merge |
| **E2E 测试门控** | 核心路径 all-pass + 新 feature 关联路径 all-pass | 阻塞 merge |
| **视觉回归门控** | 截图 diff = 0（排除已知预期变更） | 若为意外变更→回 05 |
| **性能门控** | P95 ≤ SLA，无退化 >15% | WARNING（不阻塞，记入下版本优化） |
| **安全门控** | 无 CRITICAL/HIGH 漏洞；依赖 audit exit 0 | 阻塞 merge（CRITICAL/HIGH） |
| **AC 验收门控** | 每条 AC 有对应用例且用例通过 → [[workflow:csp-verify-phase]] | 阻塞 release |
| **跨层一致性** | UI→API→DB 往返验证通过 → [[skill:csp-cross-layer-testing]] | 阻塞 release |
| **上线冒烟** | 生产环境关键路径通过（post-deploy smoke） | 触发回滚 |

### TQ.2 上线验证

部署后跑确认：

- **冒烟测试**：生产环境核心路径自动化验证（登录/注册/核心购买流程）
- **DB 迁移确认**：Schema 变更是否在生产正确执行？数据完整性？
- **可观测确认**：关键指标/日志/告警在生产中是否正常产出？→ `[[skill:csp-observability-testing]]`
- **功能开关确认**：新功能是否按预期开启/关闭？灰度比例是否正确？
- **跨版本回归冒烟**（每个 version batch 完成后）：用最新版本代码，验证最早 feature 仍可用。防止新版本改动静默破坏旧功能——原因：测试按版本隔离，版本间没有集成回归

### TQ.3 测试复盘

调用 `[[skill:csp-defect-mining]]` — 测试套件达到平台期时换方法挖掘新缺陷。
调用 `[[pattern:csp-ai-regression-testing]]` — AI 生成代码的已知缺陷模式回归。

输出 `docs/analysis/test-retro-{version}.md`（测试覆盖率/漏测分析/下版本改进）。

---

## CSP Skill 路径速查

### 测试依据与策略

| 阶段 | CSP Skill |
|------|-----------|
| 测试工程（全生命周期） | `[[skill:csp-qa-test-engineering]]`（需求分析→测试计划→策略→用例→执行→生产调查） |
| 测试用例设计 | `[[skill:csp-test-case-design]]`（7 种黑盒技术/AC 双向追溯/优先级裁剪） |
| 测试说明书（TMS） | `[[skill:csp-test-spec]]`（每模块测试基线，从需求生成 stock + 增量用例） |
| 测试工程师 | `[[skill:csp-test-engineer]]`（测试策略/编写/覆盖率分析） |
| TDD 方法论 | `[[meta:csp-tdd]]`（先写测试再写实现） |
| 测试方法论（盲点互补） | `[[meta:csp-test-methodology]]`（方法谱系：契约/属性/变异/模糊/混沌/差分/并发/无障碍/国际化/可观测/后端 mock/DB 迁移/Kotlin） |
| 缺陷挖掘 | `[[skill:csp-defect-mining]]`（测试套件平台期→换方法挖掘新缺陷） |

### 分层测试实施

| 层级 | CSP Skill |
|------|-----------|
| 单元测试（Python） | `[[skill:csp-python-testing]]`（pytest/fixtures/parametrize/mock） |
| 单元测试（TypeScript） | `[[skill:csp-typescript-testing]]`（Vitest/Jest/AAA/mock/fake-timers） |
| 单元测试（Java） | `[[skill:csp-java-testing]]`（JUnit 5/AssertJ/Mockito/Testcontainers） |
| 单元测试（Go） | `[[skill:csp-golang-testing]]`（testing/testify/mock/table-driven） |
| 单元测试（C++） | `[[skill:csp-cpp-testing]]`（GoogleTest/CTest/fixture/mock） |
| 单元测试（Rust） | `[[skill:csp-rust-testing]]`（cargo test/proptest/mock） |
| React 组件测试 | `[[skill:csp-react-testing]]`（Testing Library/Vitest/MSW） |
| API 测试 | `[[skill:csp-api-tester]]`（功能/性能/安全 OWASP API Top 10） |
| 跨层往返测试 | `[[skill:csp-cross-layer-testing]]`（UI→API→DB 一个用例串联三层断言） |
| 全链路编排测试 | `[[skill:csp-linked-test-runner]]`（seed DB→驱动 UI→验证 API→验证 DB→清理） |
| DB 状态断言 | `[[skill:csp-db-state-assertion]]`（一个动作前后 DB 变化/关联 API 调用 trace） |
| 契约测试 | `[[skill:csp-contract-testing]]`（跨服务契约/OpenAPI 校验） |
| E2E 测试 | `[[skill:csp-e2e-testing]]`（Playwright/Cypress/Selenium/全路由 sweep） |
| E2E 用例自动化 | `[[skill:csp-e2e-case-automation]]`（E2E 用例模板/自动生成） |
| 浏览器真机测试 | `[[skill:csp-browser-testing-with-devtools]]`（Chrome DevTools 实机调试） |

### UI/视觉测试

| 阶段 | CSP Skill |
|------|-----------|
| 视觉回归 | `[[skill:csp-visual-regression]]`（截图 vs 基线 diff） |
| 视觉审查 | `[[skill:csp-visual-regression-review]]`（Figma/原型 vs 实现） |
| 视觉裁决 | `[[skill:csp-visual-verdict]]`（结构化 QA 裁决） |
| UI 对齐审查 | `[[skill:csp-ui-alignment-review]]`（Figma 对齐审查） |
| H5 视觉测试 | `[[skill:csp-h5-visual-testing]]`（H5/移动端批量截图/暗色模式/交互录制） |
| Playwright UI 测试 | `[[skill:csp-playwright-ui-test]]`（DOM/network/console/screenshot/Fast Path） |

### 专项测试

| 测试类型 | CSP Skill |
|---------|-----------|
| 属性测试 | `[[skill:csp-property-based-testing]]`（随机输入验证不变量） |
| 变异测试 | `[[skill:csp-mutation-testing]]`（人为注入缺陷检验测质量） |
| 模糊测试 | `[[skill:csp-fuzz-testing]]`（随机/半随机输入找崩溃） |
| 混沌测试 | `[[skill:csp-chaos-testing]]`（注入故障观察系统行为） |
| 差分测试 | `[[skill:csp-differential-testing]]`（多实现对比找差异） |
| 并发测试 | `[[skill:csp-concurrency-testing]]`（多线程竞争/死锁/数据竞争） |
| 无障碍测试 | `[[skill:csp-a11y-testing]]`（WCAG 2.2 AA/jest-axe/Cypress axe/Lighthouse） |
| 国际化测试 | `[[skill:csp-i18n-testing]]`（多语言/时区/币种/RTL/复数） |
| 可观测测试 | `[[skill:csp-observability-testing]]`（日志/指标/链路在生产中验证） |
| DB 迁移测试 | `[[skill:csp-db-migration-testing]]`（Schema 变更正向/回滚/完整性） |
| 负载测试 | `[[skill:csp-load-testing]]`（k6/Locust/JMeter/SLA 百分位） |
| 移动设备测试 | `[[skill:csp-mobile-device-testing]]`（ADB/XCUITest/跨平台） |
| AI 盲点回归 | `[[skill:csp-ai-regression-testing]]`（AI 生成代码已知缺陷模式回归） |

### 质量门控与上线

| 阶段 | CSP Skill |
|------|-----------|
| 质量门控 | `[[workflow:csp-verify-phase]]`（AC 验证/测试全绿/门控过） |
| QA 循环工作流 | `[[skill:csp-ultraqa]]`（测试→验证→修复→重复，直到目标达成） |
| 发布管理 | `[[workflow:csp-release-manager]]`（完整质量门控+上线流程） |
| 安全审查 | `[[skill:csp-security-review]]`（鉴权/越权/注入/XSS/CSRF/依赖漏洞） |
| 设计还原审查 | `[[skill:csp-qa]]`（设计还原度/发布裁决 Pass/Warning/Fail） |

---

## 反模式速查

| 反模式 | 症状 | 正确做法 |
|--------|------|---------|
| 测试后补 | 代码写完再补测试 | TDD——先有测试依据→用例设计→测试代码→实现代码 |
| happy path 全覆盖 | 只测正常流程 | 每个无效等价类独立用例；每个非法迁移单独验证 |
| 测试与 PRD 脱节 | 测了但不知道测的是哪个 AC | AC 双向追溯：AC→用例 + 用例→AC |
| 前端只测 API | 只验证接口返回，不验证 UI 实际渲染 | E2E + 视觉回归 + 联动验证 |
| 后端不测前端关联 | 认为"API 正确=前端正确" | 跨层往返：UI→API→DB 三层断言一致 |
| E2E 替代分层 | 全写 E2E 不写单元测试 | 测试金字塔：单元 60% + 集成 25% + E2E 5-10% |
| 只看覆盖率数字 | 80% 覆盖率但全是 happy path | 覆盖率+等价类/边界/迁移覆盖率 |
| 不测 DB 状态 | 只断言 API 响应 | DB 前后状态断言 + 事务回滚验证 |
| 上线不冒烟 | 部署完就算上线 | 生产环境关键路径冒烟 + DB 迁移确认 |
| 漏测不补回归 | 线上 bug 修完不加回归测试 | 每个线上 bug → 至少 1 条回归用例 |
| 📋 已知但不修 | finding 标"已知/之前就这样"然后留着 | 要么 closed / BLOCKED / deferred。没有"📋 已知"状态 |
| grep 当验证 | 写完代码 grep 到 import 行就算通过 | 必须跑框架 build（有框架时）或 tsc/type-check（无框架时）——T0 阶段已明确项目实际的验证命令 |
| Build 后补 | "CI 挂了下次再修" / "先 push，CI 会告诉我哪里错了" | Agent 写文件时就该跑框架 build——本地验证成本远低于 CI 反馈延迟。有框架时跑 `next build` / `vite build`，不是 `tsc` |
| 模块删了测试留着 | `git rm audit_v337.py` 但 `test_v337_smoke.py` 还 import 它 | G-10: rename/delete 后 `grep -r <old_name> tests/`，断裂 import 必须同步修复或删除测试 |
| 计数断言腐烂 | sidebar 从 6 sections 改为 5，测试还 `expect(6)` | T-01: 结构变更后 `grep -r "expect.*<N>" tests/`，所有计数断言同步更新 |
| Tag 打了门控没跑 | v6.64.0 有 tag 但 mypy 报 4 条错误 | G-11: 五项全绿才允许 `git tag -a`——缺一项即 BLOCKED |
| **tsc 替代框架 build** | `tsc --noEmit` pass 但 `next build` / `vite build` 炸——CSS parse error、`@import` 路径 resolve 失败在 tsc 阶段静默通过 | 带框架的前端项目禁止以 `tsc` 替代框架 build。T0 阶段先跑框架 build，pass 了才进测试——`tsc` 不验证 CSS/模块 resolve/框架管线（详见 T0.2） |
| **精确计数断言** | `expect(items).toHaveLength(23)` / `expect(6)`——任何结构增量都破坏 | 禁止精确数字等于断言。改用 `toContain()`（存在性）/ `toBeGreaterThanOrEqual()`（防止意外删除）/ 快照测试 |
| **DB migration 未实跑** | migration chain 的 `down_revision` 只在 AST 验证，未在干净 DB 实跑 `alembic upgrade head` | 每个版本完成后在 SQLite in-memory 上跑 `alembic upgrade head && alembic downgrade base`——FK 引用/表冲突/索引名冲突在实跑时才暴露 |
| **Spec 是测试唯一真相源** | 测试用例全部从 Spec 推导，Spec 漏写了端点 → 测试全绿但端点 404 | Spec 不是唯一真相源——代码中的 API 调用也是事实需求。T0-6 前后端契约检查（静态扫描前端 API 调用 vs 后端路由）不受 Spec 完整性限制 |
| **兄弟模块不对称不报警** | `daily_digest.py` 和 `viral_chase.py` 都有 POST + GET，但 `news_radar.py` 只有 GET——没人对比兄弟文件结构 | T0-5 模块模式完整性检查——同级模块方法矩阵对比，偏离项标记 BLOCKED 或 WARNING |
| **前后端字段名不一致** | 前端定义 `overall_score: number`，后端返回 `total`，tsc 通过、请求 200，但 `undefined.toFixed(1)` 运行时炸 | T0-7 API 响应 Schema 一致性检查——对比前端 TypeScript 接口 vs 后端返回字段，不匹配 → BLOCKED |
| **前后端权限逻辑漂移** | 后端 deps.py 把个体 operator 提升为 owner，前端 effectiveRole 只提升 admin——operator 用户被前端挡在门外。后端散落 `role == "admin"` 窄检查遗漏 super_admin | T0-8 权限逻辑交叉检查——提取前后端的角色集/提升规则/受保护端点，不对称 → BLOCKED |

---

## 产物路径

```
项目根/
├── tests/                                 # 测试代码（项目既有测试根，可与 package 同层或紧邻源码）
│   ├── unit/                              #   单元测试
│   ├── integration/                       #   集成测试
│   ├── e2e/                               #   E2E 测试
│   └── fixtures/                          #   测试数据/fixtures
├── docs/analysis/
│   ├── test-basis-{version}.md           # 测试依据表（从 PRD 提取）
│   ├── test-cases-{feature}.md            # 完整用例集
│   ├── traceability-{feature}.md          # AC 双向追溯矩阵
│   └── test-retro-{version}.md            # 测试复盘（覆盖率/漏测分析）
└── .csp/
    ├── test-spec/{module}/                # TMS 基线
    ├── artifacts/verify/
    │   ├── ui-test-report.md             # E2E 执行摘要
    │   ├── h5-test/                      # H5 视觉测试产物（截图/录屏/报告）
    │   └── evidence/
    │       └── visual-diff/              # 视觉回归 diff 截图
    └── manifest.json                      # 产物索引；写入者负责登记
```

---

## 与 Pipeline 的衔接

本测试流程产出直接嵌入 `[[prompts/000-develop_pipeline_csp.md]]` S6 质量门控：

```
Pipeline S6 质量门控                   测试流程对应 Phase
──────────────────                    ─────────────────
Check 1: 测试 (verify-phase)    ←───  Phase TU + TI + TE（全部测试跑通）
Check 1.5: Backend API 测试     ←───  Phase TI（API 测试全绿）
Check 3: Build                  ←───  Phase T0（框架 build 通过，不是 tsc）
Check 4: TypeCheck              ←───  Phase T0（类型检查通过）
Check 5: AC 逐条演示             ←───  Phase TD 追溯矩阵（AC→用例→通过）
Check 5.5a: 无障碍审计          ←───  Phase TP（a11y-testing）
Check 5.5b: 前端性能            ←───  Phase TP（frontend-performance）
Check 5.5c: 跨层契约             ←───  Phase TI（cross-layer-testing）
Check 5.6: E2E 测试              ←───  Phase TE（e2e-testing）
Check 5.7: 视觉回归              ←───  Phase TV（visual-regression）
Check 5.8: DB 迁移验证           ←───  Phase TP（db-migration-testing）
Check 5.9: 安全审查              ←───  Phase TSEC（security-review）
Check 5.10: 后端性能             ←───  Phase TP（backend-performance + load-testing）

测试 findings 直接嵌入 06 门控——pass/fail + 证据。

> **产品方向审查**：Nielsen 10 可用性/模块化/用户体验/业务价值等维度的审查已移至 `[[prompts/000-product-review_csp.md]]`。测试不判断产品方向——测试验证功能是否符合 Spec。
```

---

按预检 → 依据提取 → 用例设计 → 分层实施 → 质量门控 → 上线验证链执行。

**协作时序**：规划产出 Spec → T0 预检（框架 build 通过）→ Test Pipeline TB 提取依据 + TD 设计用例 → 05 TDD 同步产出测试代码 → 06 门控验证。

**方向审查**：产品定位/UX/业务价值/技术可行性等维度的审查请使用 `[[prompts/000-product-review_csp.md]]`。

AI 自主完成，每个阶段按进度条播报，全部完成后输出总测试报告，交棒 pipeline 06 门控。

---

## 文档协作关系（v2）

```
000-product-planning_csp.md
  │  产出: ROADMAP + PRD SPEC + 技术 Spec + 任务清单
  │
  ├──→ 000-product-review_csp.md
  │     产品审查 Pipeline: R0→R1→R2→R3→R4→R5→R6→R7
  │     审查"做的东西对吗"——方向/体验/业务/技术/风险/数据/长期
  │
  ├──→ 000-test_pipeline_csp.md（本文件）
  │     测试 Pipeline: T0→TB→TD→TU→TI→TE→TV→TP→TSEC→TQ
  │     测试"做对了吗"——代码事实 + Spec → 用例 → 分层实施 → 门控
  │     T0 阶段不依赖 Spec：前后端契约检查 + 模式完整性 + 框架 Build
  │
  └──→ 000-develop_pipeline_csp.md
         开发 Pipeline: 读任务清单 → 05 实施 → 06 门控+发布 → 07 复盘
         S6 质量门控消费测试证据（Check 1-5.14）
```

- **上游输入** = 规划阶段的 ROADMAP + Spec + 任务清单
- **本文件职责** = 纯测试执行：依据→设计→分层→门控→验证
- **审查分家** = 产品方向/UX/业务审查请用 `[[prompts/000-product-review_csp.md]]`
- **项目治理** = `[[prompts/000-project-governance_csp.md]]` 定义产物路径/版本管理/文档边界

---

从第一性原理出发，找出问题的最本质原因并修复。不要默认我提出的问题定义就是正确的：请用逆向思维、挑刺式的方式审查和测试，而不是顺着现有设计思路或开发思路推进，否则只会漏测隐藏问题。先分析我真正想解决的底层需求，判断我是否把症状误认为原因、把手段误认为目标；如果存在更值得解决的问题，直接指出来。

同时深入分析代码库的 Git 历史、关键 PR 和架构演变，区分有意设计、历史遗留、以及为解决已不存在问题而引入的包袱，识别可安全移除的部分。假设一位能力强但不了解项目的新工程师明天接手，评估其理解项目的认知成本，找出命名混乱、抽象过度、职责不清、需大量上下文才能理解的代码，并提出简化方案。

全面复盘最近的 Bug、返工、回滚和重复修改，不只统计现象，而要分析共同根因，把可预防的共性问题沉淀为项目规则、自动化或 Skill 提出来不要直接写入，避免反复支付同样成本；如果找不到 skill，可在项目根目录下的 .claude/skills/ 下查找。

继续完成所有版本的任务开发，多 agent 并行（独立任务数不限制），找到相关 skill 执行任务。在我的自决授权范围内，自行定方案并解决；自行规划任务，充分思考方案细节，确保不偏差出错；未完成就继续推进，直到所有任务完成。需要决策时自我驱动给出最合理决策，实在不敢自行定夺时再询问我。先不用 worktree 的方式开发。

