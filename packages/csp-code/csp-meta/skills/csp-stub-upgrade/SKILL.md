---
name: csp-stub-upgrade
description: 从占位 stub 模块（仅骨架文件/空目录）升级为完整功能模块的标准 SOP。适用于 roadmap 中标记为 stub 的版本进入实施阶段。
version: 1.0.0
layer: 1
category: meta
phase: build
domain: architecture
scope: implementation
tools: [Read, Write, Edit, Glob, Grep, Bash]

related_skills:
  - csp-mvp-scoping
  - csp-implementation-phase

anti_rationalizations:
  "stub 已经有 __init__.py，import 不会报错，不需要急着升级": "stub 不实现任何功能——它只是让 import 不报错。延迟升级意味着下游模块在消费空壳，测试缺口会累积。"
  "不读现有 API 也能写——我知道参数大概是什么": "G-12b 违反——假定字段名和方法签名是最常见的运行时错误来源。"

triggers:
  keywords: ["stub升级", "stub到模块", "stub upgrade", "占位升级", "骨架升级"]
  intents:
    - "从 stub 目录升级为完整功能模块"
    - "Roadmap stub 版本进入实施"
  context:
    - "stub_directory"
    - "roadmap_stub_upgrade"

role: specialist
---

# Stub→Module 升级 SOP

当从一个仅含骨架/占位文件的目录（stub）升级为完整功能模块时使用。

## When to Use

- 目录仅含 `__init__.py`/`mod.rs`/`index.ts` 等占位文件，需要填充实际功能
- Roadmap 中标记为 `stub` 的版本进入实施阶段
- 需要建立模块的标准文件结构

## When NOT to Use

- 已有核心业务逻辑的模块增补功能 → 常规 05 开发流程（`csp-implementation-phase`）
- 从零创建新模块 → 使用 `csp-mvp-scoping`

## 通用升级 SOP（不限语言）

### Phase 1：探查（Inspect）

1. **探查所有被引用的类/方法/字段的实际签名**（见 G-12b 写前 API 探查）
2. **确认模块的 PMS 边界**（`.csp/product-spec/PMS-{module}.md`）
3. **确认模块的 CMS 基线**（`.csp/code-spec/{app}/CODE-MODULE-SPEC.md`，如存在）
4. **读 Spec**（`.csp/specs/SPEC-F-*-n.md`）——确认本模块需要实现的接口契约

### Phase 2：实现（Implement）

5. **写核心模块文件**（单一职责，≤200 行/文件）
6. **写模块导出文件**（`__init__.py`/`mod.rs`/`index.ts`），显式声明 `__all__` 等公共 API
7. **注册接入点**：接入路由/app factory/DI 容器（见 G-15 新模块接入点注册）

### Phase 3：验证（Verify）

8. **写单元测试**（≥5 条 per module file）
9. **Import 检查** → Lint 检查 → Type check → Test → Build 全绿
10. **写后验证清单逐项通过**（见 G-13 增强）
11. **写后 CMS re-align**：`git diff` 的模块变更写回 CMS（`entry-points.jsonl` 补入口点）

### 反模式

| 反模式 | 正确做法 |
|--------|---------|
| 不读现有 API 就开始写代码 | G-12b 强制：先探查再写 |
| 写完不跑 lint | G-13.1 强制：lint 未通过 = 未完成 |
| 不更新导出文件导致外部无法 import | `__init__.py`/`index.ts` 必须同步更新 `__all__` |
| 跳过测试直接声称完成 | 每个模块文件 ≥5 条测试 |
| 创建 API 文件但未注册到 router | G-15 强制：创建 + 注册同行 |

## 与 05 实施流程的关系

本 SOP 是 05 实施阶段中"stub→module"场景的专用快速路径。非 stub 升级场景使用标准 05 流程。
Stub 升级完成后，由 06 release-manager 按标准 S6→S7→S8 流程验证和发布。