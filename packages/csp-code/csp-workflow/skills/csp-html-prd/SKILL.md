---
name: csp-html-prd
description: 从已有 HTML 页面反向生成 PRD 文档，支持生成可切换页面说明的 HTML 评审版。棕地项目需要从已有页面理解产品现状、补 PRD 文档时使用。
version: 1.0.0
layer: 2
category: workflow
phase: define
domain: architecture
scope: analysis
tools: [Read, Write, Edit, Glob, Grep, Bash]

dependencies:
  skills: []

related_skills:
  - csp-prd-generation
  - csp-prd-review
  - csp-html-prototype
  - csp-product-spec

anti_rationalizations:
  "逐页确认太慢，一次生成全部更高效": "每页都需要用户确认才能保证准确性。一次生成全部等于赌每页都对——猜错一页，返工成本远高于逐页确认。"
  "从页面表现可以推断后端业务逻辑": "页面只能展示可观察行为。服务端规则、权限、数据校验只能标记为待确认，不能编造。"
  "原 HTML 有小问题，一并修了": "本 skill 只做反向分析。修改原文件改走 csp-html-prototype，不要在分析阶段改源文件。"

triggers:
  keywords: ["HTML反向PRD", "从页面生成PRD", "页面逆向", "html-prd", "reverse prd",
             "已有页面写需求", "从现有页面分析", "基于页面写PRD"]
  intents:
    - "补PRD文档"
    - "理解既有系统"
    - "棕地项目分析"
    - "为既有页面补需求文档"
  context:
    - "existing_html"
    - "brownfield_project"

role: specialist
---

# 从 HTML 反向生成 PRD

读取已有 HTML 及其本地依赖，结合实际页面表现和用户补充材料，整理当前实现对应的 PRD。
**HTML 是分析基线——保留原始文件，不修改或覆盖源 HTML、CSS、JavaScript。**

## When to Use

- 棕地项目需要为既有页面补 PRD 文档
- 接手已有产品，需要从页面理解当前实现的产品逻辑
- 为既有系统建立文档基线
- 需要在原型基础上叠加评审说明

## When NOT to Use

- 只有想法或文档，没有 HTML → 使用 `csp-prd-generation`
- 需要修改页面或生成新原型 → 使用 `csp-html-prototype`
- 需要从零写 PRD → 使用 `csp-prd-generation`

## 核心规则

1. **只写页面/源码能支撑的事实**——不推断后端逻辑
2. **无法确认的标记 `[NEEDS CLARIFICATION: 具体问题]`**——不编造业务规则
3. **原文件只读不修改**——所有产物写入用户指定的输出目录
4. **差异记录**——用户确认的需求与当前 HTML 不一致时，记录为"当前实现 vs 产品需求"差异
5. **来源可溯**——每条观察标注出自哪个文件/哪个页面操作

## 流程

### STEP 1：检查输入与运行页面

1. 盘点入口 HTML 及其 CSS/JS/图片/字体/本地数据依赖
2. 优先在浏览器中打开并操作页面，同时阅读源文件
3. 识别页面、视图和重要状态（独立页面/路由页/弹窗/抽屉/空/加载/成功/错误）
4. 记录无效链接、缺失资源、脚本报错——不补写为已实现功能

### STEP 2：确认页面清单

向用户展示页面清单并确认范围：

| 字段 | 说明 |
|------|------|
| 页面编号 | 稳定编号（P01, P02...） |
| 页面名称 | 根据标题和用途命名 |
| 来源位置 | HTML 文件或路由标识 |
| 入口与去向 | 可观察的进入方式和跳转目标 |
| 重要状态 | 默认/空/加载/异常等 |
| 分析状态 | 待处理/已确认/无需说明 |

### STEP 3：逐页生成说明

按确认顺序，每次只处理一页：

1. 分析页面目标、组件、操作、状态、权限、数据流
2. 只写可观察事实，推断标 `[NEEDS CLARIFICATION]`
3. 用户确认后才处理下一页

每页说明结构：
- 页面目标
- 主要组件与布局
- 关键操作与交互
- 页面状态（loading/empty/error/success/disabled/edge）
- 数据依赖（可观察到的字段/API 调用）
- 权限与角色差异（如有）
- 待确认事项

### STEP 4：汇总 Markdown PRD

所有页面确认后，汇总为结构化的 Markdown PRD：

```markdown
# {产品名称} PRD

## 1. 文档信息
## 2. 当前实现概述
## 3. 页面清单与导航关系
## 4. 页面需求说明（逐页）
## 5. 跨页面规则
## 6. 共用数据与权限
## 7. 当前实现问题与需求差异
## 8. 待确认事项
```

### STEP 5：生成 HTML 评审版（可选）

在原型基础上叠加页面说明面板：

- **并列可调模式**：原型与说明同时可见，支持拖动分隔线
- **聚焦抽屉模式**：原型默认占满，点击按钮打开说明抽屉
- 说明随页面切换自动同步

## 交付

- `PRD.md`（Markdown 完整文档）
- `PRD评审版.html`（可选，可离线打开的单文件评审版）

## 与 csp-prd-generation 的边界

| 场景 | 使用 |
|------|------|
| 已有 HTML，需要从页面逆推需求 | `csp-html-prd` |
| 只有想法/文档，需要从零写 PRD | `csp-prd-generation` |
| 既有页面 + 也需要新增功能 | 先用 `csp-html-prd` 建立基线，再用 `csp-prd-generation` 追加新功能 |