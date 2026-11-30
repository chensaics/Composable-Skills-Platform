---
name: csp-coding-standards
description: >
  Universal coding standards, best practices, and patterns for TypeScript, JavaScript, React, and Node.js development.
layer: 3
category: patterns
phase: build
domain: patterns
version: "1.0.0"
role: specialist
scope: implementation
tools: [Read, Write, Edit, Bash, Glob, Grep]
---

# Coding Standards & Best Practices

Universal coding standards applicable across all projects.

## When to Activate

- Starting a new project or module
- Reviewing code for quality and maintainability
- Refactoring existing code to follow conventions
- Enforcing naming, formatting, or structural consistency
- Setting up linting, formatting, or type-checking rules
- Onboarding new contributors to coding conventions

## Code Quality Principles

### 1. Readability First
- Code is read more than written
- Clear variable and function names
- Self-documenting code preferred over comments
- Consistent formatting

### 2. KISS (Keep It Simple, Stupid)
- Simplest solution that works
- Avoid over-engineering
- No premature optimization
- Easy to understand > clever code

### 3. DRY (Don't Repeat Yourself)
- Extract common logic into functions
- Create reusable components
- Share utilities across modules
- Avoid copy-paste programming
- **Same logic, one home**: never implement the same capability twice. Repeated logic is extracted into a method on the cohesive class (see §7) and invoked through an instance — not pasted, not reimplemented as a sibling helper.

### 4. YAGNI (You Aren't Gonna Need It)
- Don't build features before they're needed
- Avoid speculative generality
- Add complexity only when required
- Start simple, refactor when needed

### 5. Name Before You Code (Naming Ledger)
- Plan field, variable, and DB schema/table/column names **up front** and keep them consistent across the module — don't invent names mid-implementation.
- A name is decided once and reused everywhere it appears (API field ↔ DTO field ↔ DB column ↔ UI prop). Same concept carries the same name across layers; renaming is a deliberate, propagated change.
- Record the project's naming convention (snake_case vs camelCase per layer, table prefix, enum casing, boolean `is_/has_` prefix) in one place and reference it — don't re-decide per file.
- DB schema names: one stable, documented naming scheme for schemas/tables/columns/indexes; no ad-hoc aliases or synonyms for the same entity.

### 6. Constants Centralized
- All magic values (numbers, strings, thresholds, enum keys, config defaults) live in **one constants location per module/app** and are referenced by name — never inlined as a literal in two places.
- A constant is defined once and imported; duplicating the same literal across files is a code smell even when "only used twice".
- Environment/runtime knobs go through the same constants layer (with env override), not scattered `process.env.X` reads.

### 7. Class Cohesion & Instance Methods
- Group **related methods into one class**; a class is the home for the operations that share its state and responsibility — not a bag of static helpers.
- Access behavior through the **instance**, not through parallel free functions doing the same work in different files. If two functions operate on the same data the same way, they belong on the same class as one method.
- A method lives next to the state it touches; callers depend on the class's instance, so behavior is discoverable and cannot silently diverge across copy-pasted call sites.
- Cohesion test: can you describe the class's responsibility in one sentence without "and"? If not, split the class. Methods with no shared state → candidates to become a stateless utility module instead.

## TypeScript/JavaScript Standards

### Variable Naming

```typescript
// PASS: GOOD: Descriptive names
const marketSearchQuery = 'election'
const isUserAuthenticated = true
const totalRevenue = 1000

// FAIL: BAD: Unclear names
const q = 'election'
const flag = true
const x = 1000
```

### Function Naming

```typescript
// PASS: GOOD: Verb-noun pattern
async function fetchMarketData(marketId: string) { }
function calculateSimilarity(a: number[], b: number[]) { }
function isValidEmail(email: string): boolean { }

// FAIL: BAD: Unclear or noun-only
async function market(id: string) { }
function similarity(a, b) { }
function email(e) { }
```

### Immutability Pattern (CRITICAL)

```typescript
// PASS: ALWAYS use spread operator
const updatedUser = {
  ...user,
  name: 'New Name'
}

const updatedArray = [...items, newItem]

// FAIL: NEVER mutate directly
user.name = 'New Name'  // BAD
items.push(newItem)     // BAD
```

### Error Handling

```typescript
// PASS: GOOD: Comprehensive error handling
async function fetchData(url: string) {
  try {
    const response = await fetch(url)

    if (!response.ok) {
      throw new Error(`HTTP ${response.status}: ${response.statusText}`)
    }

    return await response.json()
  } catch (error) {
    console.error('Fetch failed:', error)
    throw new Error('Failed to fetch data')
  }
}

// FAIL: BAD: No error handling
async function fetchData(url) {
  const response = await fetch(url)
  return response.json()
}
```

### Async/Await Best Practices

```typescript
// PASS: GOOD: Parallel execution when possible
const [users, markets, stats] = await Promise.all([
  fetchUsers(),
  fetchMarkets(),
  fetchStats()
])

// FAIL: BAD: Sequential when unnecessary
const users = await fetchUsers()
const markets = await fetchMarkets()
const stats = await fetchStats()
```

### Type Safety

```typescript
// PASS: GOOD: Proper types
interface Market {
  id: string
  name: string
  status: 'active' | 'resolved' | 'closed'
  created_at: Date
}

function getMarket(id: string): Promise<Market> {
  // Implementation
}

// FAIL: BAD: Using 'any'
function getMarket(id: any): Promise<any> {
  // Implementation
}
```

## React Best Practices

### Component Structure

```typescript
// PASS: GOOD: Functional component with types
interface ButtonProps {
  children: React.ReactNode
  onClick: () => void
  disabled?: boolean
  variant?: 'primary' | 'secondary'
}

export function Button({
  children,
  onClick,
  disabled = false,
  variant = 'primary'
}: ButtonProps) {
  return (
    <button
      onClick={onClick}
      disabled={disabled}
      className={`btn btn-${variant}`}
    >
      {children}
    </button>
  )
}

// FAIL: BAD: No types, unclear structure
export function Button(props) {
  return <button onClick={props.onClick}>{props.children}</button>
}
```

### Custom Hooks

```typescript
// PASS: GOOD: Reusable custom hook
export function useDebounce<T>(value: T, delay: number): T {
  const [debouncedValue, setDebouncedValue] = useState<T>(value)

  useEffect(() => {
    const handler = setTimeout(() => {
      setDebouncedValue(value)
    }, delay)

    return () => clearTimeout(handler)
  }, [value, delay])

  return debouncedValue
}

// Usage
const debouncedQuery = useDebounce(searchQuery, 500)
```

### State Management

```typescript
// PASS: GOOD: Proper state updates
const [count, setCount] = useState(0)

// Functional update for state based on previous state
setCount(prev => prev + 1)

// FAIL: BAD: Direct state reference
setCount(count + 1)  // Can be stale in async scenarios
```

### Conditional Rendering

```typescript
// PASS: GOOD: Clear conditional rendering
{isLoading && <Spinner />}
{error && <ErrorMessage error={error} />}
{data && <DataDisplay data={data} />}

// FAIL: BAD: Ternary hell
{isLoading ? <Spinner /> : error ? <ErrorMessage error={error} /> : data ? <DataDisplay data={data} /> : null}
```

## API Design Standards

### REST API Conventions

```
GET    /api/markets              # List all markets
GET    /api/markets/:id          # Get specific market
POST   /api/markets              # Create new market
PUT    /api/markets/:id          # Update market (full)
PATCH  /api/markets/:id          # Update market (partial)
DELETE /api/markets/:id          # Delete market

# Query parameters for filtering
GET /api/markets?status=active&limit=10&offset=0
```

### Response Format

```typescript
// PASS: GOOD: Consistent response structure
interface ApiResponse<T> {
  success: boolean
  data?: T
  error?: string
  meta?: {
    total: number
    page: number
    limit: number
  }
}

// Success response
return NextResponse.json({
  success: true,
  data: markets,
  meta: { total: 100, page: 1, limit: 10 }
})

// Error response
return NextResponse.json({
  success: false,
  error: 'Invalid request'
}, { status: 400 })
```

### Input Validation

```typescript
import { z } from 'zod'

// PASS: GOOD: Schema validation
const CreateMarketSchema = z.object({
  name: z.string().min(1).max(200),
  description: z.string().min(1).max(2000),
  endDate: z.string().datetime(),
  categories: z.array(z.string()).min(1)
})

export async function POST(request: Request) {
  const body = await request.json()

  try {
    const validated = CreateMarketSchema.parse(body)
    // Proceed with validated data
  } catch (error) {
    if (error instanceof z.ZodError) {
      return NextResponse.json({
        success: false,
        error: 'Validation failed',
        details: error.errors
      }, { status: 400 })
    }
  }
}
```

## File Organization

### Project Structure

```
src/
├── app/                    # Next.js App Router
│   ├── api/               # API routes
│   ├── markets/           # Market pages
│   └── (auth)/           # Auth pages (route groups)
├── components/            # React components
│   ├── ui/               # Generic UI components
│   ├── forms/            # Form components
│   └── layouts/          # Layout components
├── hooks/                # Custom React hooks
├── lib/                  # Utilities and configs
│   ├── api/             # API clients
│   ├── utils/           # Helper functions
│   └── constants/       # Constants
├── types/                # TypeScript types
└── styles/              # Global styles
```

### File Naming

```
components/Button.tsx          # PascalCase for components
hooks/useAuth.ts              # camelCase with 'use' prefix
lib/formatDate.ts             # camelCase for utilities
types/market.types.ts         # camelCase with .types suffix
```

### File Naming — Anti-Pattern: Version Numbers in Filenames (CRITICAL)

**文件/目录禁止包含版本号。** 文件不应命名为 `handler_v2.ts`、`v60.py`、`model-v1.go`、`service-v3.java`。

| 错误 ❌ | 正确 ✅ |
|---------|--------|
| `api_v1.py` | `api.py` |
| `user-v2.ts` | `user.ts` |
| `v60_handler.py` | `handler.py` |
| `diagram-v1.schema.json` | `diagram.schema.json` |

**版本管理的正确位置：**
- API 版本放 URL：`/v1/users`（不是 `users_v1.py`）
- Schema 版本放文件元数据：`"$schema": "https://.../v1/diagram.schema.json"`（不是 `diagram-v1.schema.json`）
- 迭代版本放 Git 历史 + tag（不是文件名后缀）

**约束原则：「历史不改、新增禁用」**
- **历史不改**：存量系统中已存在按版本命名的文件，已有 import/reference 依赖链；不强制批量重命名（风险不可控）
- **新增禁用**：任何新建文件（含新模块、新项目）绝对禁止在文件名或目录名中嵌入版本号；Code Review 时此类命名视为 **BLOCKING 级发现**，必须改名后才能合并

### Module Lifecycle — Rename/Delete Must Cascade Test References (CRITICAL)

**模块 rename/delete 时，必须扫描并同步修复所有测试引用。** 这是 G-09（禁版本号命名）的补充——G-09 管"命名"，G-10 管"改名后的副作用范围"。

| 操作 | 必须执行的检查 | 门禁 |
|------|-------------|------|
| `git mv` / rename .py/.ts/.tsx | `grep -r <old_import_path> tests/`，命中项全部修复 | `pytest --collect-only` exit 0 / `vitest run` exit 0 |
| `git rm` 文件 | `grep -r <deleted_module_name> tests/`，断裂 import 必须修复或删除对应测试 | 同上 |
| ORM `__tablename__` 变更 | `grep -r <old_tablename> tests/`，测试中断言 `__tablename__` 的地方同步更新 | `pytest --collect-only` exit 0 |
| Sidebar config / route registry 条目数变更 | `grep -r "expect.*<N>" tests/`（N 为旧条目数），所有计数断言同步更新 | `vitest run` exit 0 |

**红线：**
- **禁止留下 import 断裂的测试文件**。测试文件 import 已删除的模块 → BLOCKED，必须先修复测试再提交。
- **禁止测试断言滞后于代码结构**。sidebar sections 从 6 改为 5，测试中 `expect(sections).toHaveLength(6)` → BLOCKED。
- **CI 门禁**：`pytest --collect-only` exit ≠0 或 `vitest run` exit ≠0 → 阻断 merge。

### Client-Side Persistence Symmetry（客户端持久化对称性）

**保存路径和加载路径必须对称。** 这是数据完整性的最低保障——save 用了哪些存储介质，load 必须覆盖相同的回退链。

| 模式 | 说明 | 示例 |
|------|------|------|
| **回退链对称** | save 路径有 N 个降级目标，load 路径必须有相同的 N 个回退源 | save: API → IndexedDB → localStorage; load: IndexedDB → localStorage（❌ 缺 localStorage 回退） |
| **写入后读回** | 任何持久化操作后，立即从存储介质读回并断言数据一致 | `save(doc)` → `load(doc.id)` → `assert loaded == doc` |
| **降级触发条件一致** | save 降级到 localStorage 的条件，load 也必须知道"什么时候该读 localStorage" | save 在 API 失败后降级到 localStorage; load 必须在 IndexedDB 为空或失败时回退到 localStorage |

**红线**：
- **新增 save 降级目标 → 必须同步新增 load 回退源**。save 加了 localStorage fallback，load 不加 → BLOCKED。
- **写后验证**：任何 persist 操作后，必须有对应的 read-back 测试断言。测试仅 mock response 不算——必须经过真实的序列化/反序列化链路。

### File Naming — Anti-Pattern: Timestamp / Date Prefix (CRITICAL)

**文件绝对禁止以时间戳、日期开头。** 时间信息属于 Git，不属于文件名。

| 错误 ❌ | 正确 ✅ |
|---------|--------|
| `20261113_174837_rename_tables.py` | `rename_version_prefixed_tables.py` |
| `20260115_add_user_table.py` | `add_user_table.py` |
| `0115_migration.py` | `migration_add_user.py` |
| `v20260115_migration.py` | `migration.py` |

**核心原则：「时间归 Git，语义归文件名」**
- Git 记录了每个文件的创建时间 (`git log --diff-filter=A --follow -- <file>`)、最后修改时间和修改人
- 文件名必须描述**这个文件做什么**（语义意图），而不是**什么时候写的**（时间产物）
- 以 `20261113_174837_` 开头的文件名，前 15 个字符不包含任何语义信息
- Python 中以数字开头的模块无法被 `import`（语法错误）

**脚本也不例外：** "这只是个一次性脚本"不是借口。脚本也是代码库的一部分，同样需要可发现、可搜索。

**Code Review：** 任何包含时间戳/日期前缀的新文件，属于 **BLOCKING 级发现**，必须改名后才能合并。

**需要有序执行时：**
```bash
# 正确：用显式序号或有序 manifest
migrations/
├── 001_add_user_roles.py      # 序号清晰，一眼可知顺序
├── 002_add_orders.py
└── 003_backfill_data.py

# 或者
# run_all.py
scripts = [
    "add_user_roles",           # 按执行顺序排列
    "add_orders",
    "backfill_data",
]
```

### 8. Cross-Layer Field Alignment — 跨层字段对齐（CRITICAL）

**当你在任意一层新增一个字段时，必须同步更新所有关联层。单层字段新增而忽略其他层是 BLOCKING 级缺陷。**

```
新增字段 → 更新全部四层：
  ┌─────────────────────────────────────────────┐
  │ Layer 1  DB Schema    │  DDL migration     │
  │ Layer 2  ORM/Model    │  Entity/Prisma/等   │
  │ Layer 3  API Contract │  request/response   │
  │ Layer 4  Frontend     │  类型定义 + 表单     │
  └─────────────────────────────────────────────┘
```

**强制规则：**
- 新增 API 字段 → 必须有对应的 DB migration（新增列或 JSONB key）
- 新增 DB 列 → 必须更新 ORM model + API schema + 前端类型
- 新增前端表单字段 → 必须有对应的 API schema + DB 存储
- 任何单层变更，Code Review 必须检查其余三层是否同步

**反模式**：
```
❌ "我先加个 API 字段，数据库后面再加"    → 上线即炸
❌ "这个字段只在 ORM 里用到，不用 migration"  → 表结构漂移
❌ "前端先做，后端以后再说"                    → 永远不做
```

**检查方式**：
1. PR 涉及 schema/model/API/frontend 任一文件 → reviewer 必须确认其余三层对应变更存在
2. 缺失对应层变更 → BLOCKING finding，注明缺失哪一层

### G-16: API Response Field Sync — 前后端响应字段同步（CRITICAL）

**触发**：后端修改 API 响应 shape（新增/重命名/删除字段、改类型）。

**规则**：后端修改 API 响应字段后，**同一次 commit 必须同步更新前端 TypeScript 接口/类型定义**。禁止"后端改字段，前端下个 PR 再跟"——两 commit 之间前端类型已过时。

**为什么 tsc/build/单元测试都抓不住**（复盘实证）：
- 前端定义 `interface TitleScore { overall_score: number }`，后端返回 `{ total: 85.5 }`
- `tsc --noEmit` 通过（interface 语法正确，`score.overall_score` 类型推断为 number）
- 框架 build 通过（CSS/模块 resolve 无问题）
- 单元测试通过（mock 数据用了相同的 interface）
- 但运行时：`score.overall_score.toFixed(1)` → `undefined.toFixed(1)` → **TypeError**

**防御**：
- 运行时：API 响应消费处使用可选链 `score?.overall_score?.toFixed(1) ?? '--'`
- 静态检查：T0-7 阶段对比前端 TS 接口字段 vs 后端 handler 返回字段

### G-17: Permission Logic Single-Source — 权限逻辑单源原则（CRITICAL）

**触发**：前后端各自实现了角色判断/权限校验。

**规则**：权限角色定义和提升规则必须有**单一来源**。禁止前后端各自独立维护——前后端对"operator 算不算管理员"给出不同答案只是时间问题。

**反例**（复盘实证）：
- 后端 deps.py 提升规则：`admin → owner, operator → owner`
- 前端 effectiveRole 提升规则：`admin → super_admin`（**缺 operator**）
- 后端散落 `role == "admin"` 窄检查（**遗漏 super_admin**）
- → operator 用户：后端视为 owner，前端视为普通用户 → 被挡在管理功能外
- → super_admin 用户：后端窄检查不识别 → 被挡在 /users 和 /observability API 外

**正确模式**：从共享常量/配置文件导出角色枚举和提升规则，前后端共同引用：
```typescript
// shared/constants/roles.ts
export const ROLE_HIERARCHY = {
  owner: 100, super_admin: 90, admin: 80, operator: 50, member: 10,
} as const;
export const SOLO_USER_ELEVATION = {
  admin: 'owner', operator: 'owner',
} as const;
```

### G-18: File Size Budget — 文件大小预算（CRITICAL）

**触发**：向任何已超过 500 行的文件中添加代码。

**规则**：文件超过 500 行后，**先拆分再添加**——禁止让 God Module 继续膨胀。所有新增逻辑必须放入新文件/新模块，然后从原文件 import 或注册。

**为什么 God Module 会长大**（复盘实证）：
- `harness/loop/__init__.py` 审计时 1180 行 → 后续迭代 1499 行（+27%）
- `gateway/startup/__init__.py` 审计时 1017 行 → 后续迭代 1255 行（+23%）
- Agent 被要求"加一个新功能到 loop 里"→ 自然地在 `__init__.py` 末尾追加，不做拆分
- 不是因为 Agent "不会写代码"——是因为没有被告知"500 行是硬上限"

**执行**：
```bash
# 添加代码前检查目标文件大小
wc -l <target_file>
# > 500 → 先拆再写；≤ 500 → 可追加但要在 commit message 中标注当前行数
```

**G-18 本身不超过 500 行的例外**：纯配置/声明式文件（`settings.py`、`constants.ts`、`routes.ts`）不受限制——它们的行数增长是声明式自然增长，不是逻辑耦合。

### G-19: Architecture Layer Enforcement — 分层架构强制（CRITICAL）

**触发**：在 REST/handler/controller 层新增代码，需要访问 domain 对象（agent/memory/业务实体）。

**规则**：REST/handler 层 **禁止直接导入 Domain 对象**。中间必须有 Service 层：
```
REST/handler  →  Service（业务编排/校验/事务管理）→ Domain（纯业务逻辑）
```

**为什么直接穿层会导致架构腐烂**（复盘实证）：
- 20+ 个 REST 模块中仅 3 个有中间 service 层，其余从 `maysii.agents.*` / `maysii.memory.*` 直接导入
- 审计标记 H-01，至今核心路径未改造
- 后果：REST 与 Domain 双向耦合，无法独立演化，也无法提供传输无关的校验逻辑

**铁律**：
- REST handler 只做三件事：参数解析 → 调用 Service → 构造 HTTP 响应
- Service 负责：业务规则编排、事务边界、跨域协调
- Domain 负责：纯业务逻辑、不感知 HTTP/传输层

**检查**（提交前）：
```bash
# handler 文件不应直接 import domain 模块
grep -rn "from \.\.domain\|from maysii\.agents\|from maysii\.memory" gateway/rest/
# 命中 → BLOCKED，必须有 service 层
```

### G-20: Config Fail-Loud — 配置失败即报错（CRITICAL）

**触发**：新增配置项、配置文件加载逻辑、或 startup hook。

**规则**：关键配置缺失时 **必须 raise / 拒绝启动**，禁止静默降级到默认值。`bare except` 吞错而不重新抛出 → BLOCKED。

**为什么静默降级是最隐蔽的故障模式**（复盘实证）：
- `config/io.py:42`：配置文件不存在时返回全默认值 Config
- 117+ 个配置字段标记 `Field(None)`
- startup 中 29 处 `bare except: pass`（审计时 25 处，还在增长）
- 后果：配置文件丢失/误删 → 系统静默以降级配置运行 → 无告警、无拒绝启动 → /health 显示 OK

**铁律**：
- 配置项非 Optional → 缺失时 raise `ConfigurationError`
- Bare except **必须包含** `logger.error` + `raise`（或系统级 fail-fast），禁止 `except: pass`
- 启动钩子失败 → 记录失败原因 + 拒绝启动，禁止静默跳过

**检查**：
```bash
# 检测裸 except 吞错
grep -rn "except Exception:" --include="*.py" | grep -v "raise\|logger\.error\|logger\.exception"
# 命中 → WARNING（需人工确认是否为有意降级）
```

### G-21: State Persistence for New Stateful Components — 有状态组件持久化检查

**触发**：创建任何持有运行时状态的组件（scheduler/cache/queue/session/状态机）。

**规则**：任何持有用户可感知状态的组件，必须在创建时文档化其持久化策略。**"内存态即状态"不是策略**——重启丢数据是风险，不是设计选择。

**检查矩阵**：

| 组件类型 | 必须回答 | 如果答案是"不持久化" |
|---------|---------|-------------------|
| Scheduler/定时任务 | 重启后任务会丢失吗？| 标记为 `persistence: none` + 注明容忍度 |
| 会话/用户状态 | 重启后用户需要重新登录/重新操作吗？| 标记为 `persistence: none` + 注明 UX 影响 |
| 消息队列/Delivery | 崩溃时未投递消息会丢失吗？| 必须持久化——消息丢失不可接受 |

**反例**（复盘实证）：
- APScheduler `AsyncIOScheduler`（内存态，无 `SQLAlchemyJobStore`）→ 重启丢所有定时任务
- CollaborationEngine 会话 `dict`（内存态）→ 多实例不共享
- Delivery 队列 `asyncio.Queue`（内存态）→ 崩溃即丢消息

### G-22: Observability Opt-Out, Not Opt-In — 可观测性默认开启

**触发**：新增任何运行时代码路径（API 端点/后台任务/定时任务/消息消费者）。

**规则**：新增运行时代码路径必须默认产出可观测信号（结构化日志/链路 span/关键指标至少其一）。关闭可观测性是**显式的运维决策**，不是 Agent 创建组件时的默认行为。

**为什么默认关闭会导致生产盲区**（复盘实证）：
- `observability/tracer.py` 默认 `enabled=False`——生产环境需要运维显式设置环境变量 + 部署 Collector
- 后果：开发环境一切正常，生产环境诊断等于黑盒——无 trace、无 span、无关键路径指标

**Agent 创建组件时的最低要求**：
- 每个新的 API 端点 → 至少一条结构化日志（含 correlation_id）
- 每个新的后台任务 → 至少一个 span + 完成/失败日志
- 可观测性基础设施（tracer/metrics exporter）→ 默认 enabled=True，通过环境变量 opt-out

**检查**：
```bash
# 新增 API 文件是否有关键日志
git diff --cached --name-only | grep "api\|router\|handler" | while read f; do
  grep -q "logger\." "$f" || echo "WARNING: $f — 无日志输出"
done
```

### G-23: Version Checkpoint Sync — 版本同步门控（CRITICAL）

**触发**：版本发布（`git tag -a vX.Y.Z` 或 06 done）。

**规则**：打 annotated tag 后，以下文件必须**同 commit 同步**更新到当前版本号：
- `.csp/lifecycle-state.json`（运行时真相）
- `.csp/AGENTS.md`（Agent 配置）
- `CHANGELOG.md`（发布记录）

**为什么版本漂移是系统性故障**（复盘实证）：
- AGENTS.md 停留在 v7.68.0，实际版本已到 v7.90.0——落后 22 个版本
- lifecycle-state.json 停留在 v7.76.0——落后 14 个版本
- 后果：新 Agent 读取过时配置，按 22 个版本前的规则执行

**检查**（06 done 后、push 前）：
```bash
# 三项版本号必须一致
tag_ver=$(git describe --tags --abbrev=0)
lifecycle_ver=$(jq -r '.current_version' .csp/lifecycle-state.json)
agents_ver=$(grep 'version:' .csp/AGENTS.md | head -1 | grep -oP 'v?\d+\.\d+\.\d+')
# 不一致 → BLOCKED，同步后再 push
```

### G-24: Index Consistency — 索引一致性（CRITICAL）

**触发**：新增/重命名/删除 CSP 模块（PMS/CMS/TMS 任一条目）。

**规则**：任何模块变更必须在**同 commit** 更新对应索引文件：
- PMS（项目模块系统）：新增模块 → `INDEX.md` 追加条目 + 更新模块计数
- CMS（内容管理系统）：蒸馏产出 → 更新对应 M* 状态标记
- TMS（任务管理系统）：新增任务 → `TASK-INDEX.md` 追加条目

**为什么索引漂移导致"孤儿条目"**（复盘实证）：
- `audit-and-dsr` 模块已存在但不在 PMS 索引中（孤儿）
- `M7.1-test-strategy` 任务已产出但不在 TMS 索引中（遗漏）
- 后果：下游流程按索引遍历 → 孤儿模块不被发现、不被测试、不被维护

**检查**：
```bash
# PMS：对比 modules/ 目录 vs INDEX.md 条目
diff <(ls -d modules/*/ | xargs -n1 basename | sort) \
     <(grep '^- \[' INDEX.md | grep -oP '\[.*?\]' | tr -d '[]' | sort)
# 文件夹存在但索引缺失 → BLOCKED
```

### G-24: Index Consistency — 索引一致性

**触发**：创建新版本 spec/task/dev-log/release-notes 后。

**规则**：新版本产物产出后，旧版本必须在**同一 checkpoint commit 或下一 commit** 中归档：
```
.csp/specs/v7.90.0/     ← 新版本 spec（当前工作区）
.csp/specs/archive/     ← v7.89.0 及之前的 spec（已归档，只读）
```

**为什么旧文件堆积会腐蚀可维护性**（复盘实证）：
- `.csp/specs/` 下堆积 39 个版本目录，`.csp/tasks/` 下 21 个
- 归档前无人知道哪些是"当前有效"、哪些是"历史只读"
- 后果：Agent 检索时需遍历全部目录，读取过时 spec 的概率随版本数线性增长

**归档判断**：
- spec/task 版本号 < current_version → 可归档
- dev-log 超过 30 天未更新 → 可归档
- release-notes 对应版本已 superseded → 可归档

**红线**：不得在有活跃引用的文件上直接归档——先检查 `grep -r "<file_path>" .csp/` 确认无活跃引用。

### G-25: Documentation Lifecycle — 文档归档纪律

**触发**：新增/重命名/删除任何被索引追踪的实体（PMS 模块/CMS 组件/TMS 任务/文档）。

**规则**：实体变更时，对应的 index 文件必须在**同一 commit** 中更新：
- 新增模块 → PMS index +1
- 删除模块 → PMS index -1 + 标注废弃原因
- 新增任务 → TMS index +1
- 重命名 → index 中更新名称 + grep 所有引用同步更新

**检查**（提交前）：
```bash
# 新增了模块但 index 没更新？
git diff --cached --name-only | grep "modules/" | while read f; do
  module_name=$(echo "$f" | cut -d'/' -f2)
  grep -q "$module_name" INDEX.md || echo "BLOCKED: $module_name not in index"
done
```

### G-26: Build Artifact Hygiene — 构建产物卫生

**触发**：任何时候。这是持续性的卫生规则，不是 checkpoint 规则。

**规则**：构建缓存和测试输出目录 **必须在 `.gitignore` 中**，Agent **不得提交** 以下目录：
- `.mypy_cache/` `.ruff_cache/` `.pytest_cache/` — 类型/lint/测试缓存
- `.coverage` `htmlcov/` — 覆盖率输出
- `playwright-report/` `test-results/` — 浏览器测试输出
- `node_modules/` `.venv/` `__pycache__/` — 依赖和编译缓存

**为什么缓存进入仓库会滚雪球**（复盘实证）：
- `.mypy_cache/` 548MB 被提交进仓库——每次 CI 重建都会重新生成，但 .git 历史永久保留了这些二进制 blob
- 后果：clone 时间随缓存提交次数线性增长，且 diff 中充斥不可读的二进制变更

**检查**：
```bash
# .gitignore 是否覆盖了所有缓存目录
for dir in .mypy_cache .ruff_cache .pytest_cache .coverage playwright-report; do
  grep -q "^$dir" .gitignore || echo "MISSING: $dir not in .gitignore"
done
```

## Comments & Documentation

### When to Comment

```typescript
// PASS: GOOD: Explain WHY, not WHAT
// Use exponential backoff to avoid overwhelming the API during outages
const delay = Math.min(1000 * Math.pow(2, retryCount), 30000)

// Deliberately using mutation here for performance with large arrays
items.push(newItem)

// FAIL: BAD: Stating the obvious
// Increment counter by 1
count++

// Set name to user's name
name = user.name
```

### JSDoc for Public APIs

```typescript
/**
 * Searches markets using semantic similarity.
 *
 * @param query - Natural language search query
 * @param limit - Maximum number of results (default: 10)
 * @returns Array of markets sorted by similarity score
 * @throws {Error} If OpenAI API fails or Redis unavailable
 *
 * @example
 * ```typescript
 * const results = await searchMarkets('election', 5)
 * console.log(results[0].name) // "Trump vs Biden"
 * ```
 */
export async function searchMarkets(
  query: string,
  limit: number = 10
): Promise<Market[]> {
  // Implementation
}
```

## Performance Best Practices

### Memoization

```typescript
import { useMemo, useCallback } from 'react'

// PASS: GOOD: Memoize expensive computations
// Copy before sorting - Array.prototype.sort mutates in place
const sortedMarkets = useMemo(() => {
  return [...markets].sort((a, b) => b.volume - a.volume)
}, [markets])

// PASS: GOOD: Memoize callbacks
const handleSearch = useCallback((query: string) => {
  setSearchQuery(query)
}, [])
```

### Lazy Loading

```typescript
import { lazy, Suspense } from 'react'

// PASS: GOOD: Lazy load heavy components
const HeavyChart = lazy(() => import('./HeavyChart'))

export function Dashboard() {
  return (
    <Suspense fallback={<Spinner />}>
      <HeavyChart />
    </Suspense>
  )
}
```

### Database Queries

```typescript
// PASS: GOOD: Select only needed columns
const { data } = await supabase
  .from('markets')
  .select('id, name, status')
  .limit(10)

// FAIL: BAD: Select everything
const { data } = await supabase
  .from('markets')
  .select('*')
```

## Testing Standards

### Test Structure (AAA Pattern)

```typescript
test('calculates similarity correctly', () => {
  // Arrange
  const vector1 = [1, 0, 0]
  const vector2 = [0, 1, 0]

  // Act
  const similarity = calculateCosineSimilarity(vector1, vector2)

  // Assert
  expect(similarity).toBe(0)
})
```

### Test Naming

```typescript
// PASS: GOOD: Descriptive test names
test('returns empty array when no markets match query', () => { })
test('throws error when OpenAI API key is missing', () => { })
test('falls back to substring search when Redis unavailable', () => { })

// FAIL: BAD: Vague test names
test('works', () => { })
test('test search', () => { })
```

## Code Smell Detection

Watch for these anti-patterns:

### 1. Long Functions
```typescript
// FAIL: BAD: Function > 50 lines
function processMarketData() {
  // 100 lines of code
}

// PASS: GOOD: Split into smaller functions
function processMarketData() {
  const validated = validateData()
  const transformed = transformData(validated)
  return saveData(transformed)
}
```

### 2. Deep Nesting
```typescript
// FAIL: BAD: 5+ levels of nesting
if (user) {
  if (user.isAdmin) {
    if (market) {
      if (market.isActive) {
        if (hasPermission) {
          // Do something
        }
      }
    }
  }
}

// PASS: GOOD: Early returns
if (!user) return
if (!user.isAdmin) return
if (!market) return
if (!market.isActive) return
if (!hasPermission) return

// Do something
```

### 3. Magic Numbers
```typescript
// FAIL: BAD: Unexplained numbers
if (retryCount > 3) { }
setTimeout(callback, 500)

// PASS: GOOD: Named constants
const MAX_RETRIES = 3
const DEBOUNCE_DELAY_MS = 500

if (retryCount > MAX_RETRIES) { }
setTimeout(callback, DEBOUNCE_DELAY_MS)
```

**Remember**: Code quality is not negotiable. Clear, maintainable code enables rapid development and confident refactoring.
