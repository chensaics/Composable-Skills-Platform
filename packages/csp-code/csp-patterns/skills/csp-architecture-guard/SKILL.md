---
name: csp-architecture-guard
description: >
  Architecture guard that validates layer boundaries, file size budgets, config safety, state persistence, and observability coverage at code-change time — before the change is committed. Use when adding code to any existing file >500 lines, when creating REST/handler code that accesses domain objects, when adding config or startup hooks, when creating stateful components (scheduler/cache/queue/session), or when adding new runtime code paths. Prevents God Module growth, layer violations, silent degradation, and production blind spots.
layer: 3
category: patterns
phase: build
domain: architecture
role: guardian
scope: implementation
tools: [Read, Grep, Glob, Bash]
version: "0.1.0"
triggers:
  - "分层检查"
  - "架构门禁"
  - "文件大小检查"
  - "layer check"
  - "architecture guard"
  - "God Module"
  - "配置安全"
  - "状态持久化"
  - "可观测性"
related_skills:
  - [[csp-coding-standards]]
  - [[csp-cross-layer-testing]]
  - [[csp-security-review]]
  - [[csp-observability-and-instrumentation]]
anti_rationalizations:
  "就加几行,下个 PR 再拆": "G-18: 文件 >500 行 → 先拆再写，不在 God Module 末尾追加"
  "这个 handler 很简单,不需要 service 层": "G-19: Transport 层禁止直接导入 Domain。简单不是绕过分层的理由——三层 handler 今天很简单，明天就复杂了"
  "配置不存在用默认值就行": "G-20: 关键配置缺失必须 raise。静默降级在生产中等于无告警故障"
  "内存态就够了,单机部署不需要持久化": "G-21: 必须有文档化的持久化策略或容忍说明。'不持久化'是决策，'没想过'是疏忽"
  "tracer 默认关掉,需要用的时候再开": "G-22: 可观测性默认开启。关闭是运维的显式决策，不是 Agent 创建代码时的默认"
---

# Architecture Guard

Validates 6 architecture dimensions at code-change time — before the change is committed, not post-hoc in an audit.

## When to Activate

- Adding code to any file with `wc -l` > 500
- Creating/modifying REST/handler/controller code that imports from domain packages
- Adding new config fields, config loaders, or startup hooks
- Creating new stateful components (scheduler, cache, queue, session, state machine)
- Adding new API endpoints, background tasks, cron jobs, or message consumers
- Code review of any architectural change

## The 6 Guard Dimensions

### Guard 1: File Size Budget (G-18)

```
Rule:  Never add code to a logic file >500 lines without splitting first.
       Pure config/declarative files (settings.py, constants.ts, routes.py) are exempt.

Check: wc -l <target_file>
       >500 → BLOCKED (must split before adding)
       ≤500 → OK but note current line count in commit message

Split strategy:
  - God Module with mixed concerns → extract cohesive groups into new modules
  - Flat directory with one fat file → create sub-package with __init__.py re-exports
  - Generator/aspect-oriented → split by concern (think.py, act.py, observe.py)
```

### Guard 2: Layer Boundary (G-19)

```
Rule:  Transport layer (REST/gRPC/WS handler) MUST NOT import Domain directly.
       Must go through Service layer.

Check: grep -rn "from.*domain\|from.*agents\|from.*memory" <handler_dir>/
       Hit without corresponding service import → BLOCKED

Handler anatomy:
  def handler(request):
      params = parse(request)        # 1. Parse transport input
      result = service.do(params)     # 2. Call Service (NOT domain)
      return to_response(result)      # 3. Build transport output

Service anatomy:
  def do(params):
      validated = validate(params)    # Business rules
      with transaction():             # Transaction boundary
          domain_result = domain.op() # Pure domain logic
      return domain_result
```

### Guard 3: Config Safety (G-20)

```
Rule:  Critical config missing → raise, don't silently fall back.
       Bare except: pass → BLOCKED.

Check: grep -rn "except Exception:" <dir>/ | grep -v "raise\|logger.error\|logger.exception"
       Hit → WARNING (manual review needed — some are intentional)

       grep -rn "Field(None)" <config_schema>/
       Hit → WARNING (is default really safe for production?)

Startup hook pattern:
  try:
      init_component()
  except Exception as e:
      logger.error(f"FATAL: component init failed: {e}")
      raise  # ← MUST re-raise or sys.exit(1)
```

### Guard 4: State Persistence Audit (G-21)

```
Rule:  Any new stateful component MUST document its persistence strategy.
       "In-memory only" requires explicit tolerance documentation.

Check: git diff --cached | grep -E "scheduler|cache|queue|session|AsyncIOScheduler|asyncio.Queue|dict.*=.*\{\}"
       New stateful component without persistence doc → WARNING

Persistence decision matrix:
  Component type          | Must answer                | If "not persisted"
  scheduler/cron          | Tasks survive restart?     | Document tolerance window
  session/user state      | User re-login on restart?  | Document UX impact
  message queue/delivery  | Messages survive crash?    | MUST persist (data loss)
```

### Guard 5: Observability Coverage (G-22)

```
Rule:  New runtime code paths MUST produce observability signals by default.
       tracer/metrics exporter default: enabled=true, opt-out via env var.

Check: git diff --cached --name-only | grep "api\|router\|handler\|task\|cron"
       New file without structured logging → WARNING

Minimum signal per path type:
  API endpoint  → logger.info(f"{method} {path}", extra={"correlation_id": ...})
  Background    → with tracer.start_span("task_name") + logger on complete/fail
  Cron job      → logger.info("cron: {name} started/completed/failed")
```

### Guard 6: Dead Code & OCP Violation

```
Rule:  Plugin extension points must not require manual map updates.
       Dead code (no-op loaders, unused compat shims) → flag for removal.

Check: grep -rn "type\(.*, ().*, \{\}" --include="*.py"
       Dynamic type creation for compat → tech debt, flag for removal timeline

       For any file named loader.py / registry.py:
       Does adding a new plugin require editing this file?
       Yes → OCP violation (flag, not block, but note in tech debt)
```

## Integration with CSP Pipeline

```
T0 Architecture Gate (test pipeline)
  ├── T0-9:  File size budget
  ├── T0-10: Layer boundary
  ├── T0-11: Config fail-loud
  ├── T0-12: State persistence audit
  └── T0-13: Observability coverage

05 Entry Gate (develop pipeline)
  └── Before writing code → run Guard 1 (file size) + Guard 2 (layer boundary)

06 Quality Gate (develop pipeline)
  └── Check 5.19~5.23
```

## Anti-Patterns

| Pattern | Why It Happens | Fix |
|---------|---------------|-----|
| "Just append to the end" | Agent defaults to appending to existing files | G-18: >500 lines → split first |
| "Simple handler, no service needed" | Service layer feels like overhead for simple CRUD | G-19: Handler has 3 lines today, 50 tomorrow. Layer now |
| "Config fallback to defaults" | Quick dev loop, forget production | G-20: Critical config missing → crash, don't hide |
| "In-memory is fine for now" | SQLite single-node development mindset | G-21: Document persistence strategy at creation time |
| "Tracer off by default" | Avoids collector dependency in dev | G-22: Turn on by default, opt-out is an ops decision |