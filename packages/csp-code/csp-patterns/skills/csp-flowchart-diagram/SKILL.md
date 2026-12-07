---
name: csp-flowchart-diagram
description: 生成业务流程图、泳道图、矩阵泳道图和可编辑 draw.io 文件，支持三格式交付（.drawio + SVG HTML + PNG）。CS<span class=""></span>P 已有 csp-drawio 负责基础 draw.io，csp-tech-diagram 负责技术架构图——本 skill 专做业务流程图。
version: 1.0.0
layer: 3
category: design
phase: plan
domain: patterns
scope: design
tools: [Read, Write, Edit, Glob, Grep, Bash]

related_skills:
  - csp-drawio
  - csp-tech-diagram
  - csp-user-flow
  - csp-sitemap

triggers:
  keywords: ["流程图", "泳道图", "业务流程图", "流程泳道", "BPMN", "draw.io流程图",
             "角色泳道", "审批流", "业务流程", "flowchart", "swimlane", "matrix-swimlane"]
  intents:
    - "绘制业务流程图"
    - "画角色泳道图"
    - "生成可编辑流程图"
    - "业务流程可视化"

anti_rationalizations:
  "放个 Mermaid 就够了": "Mermaid 适合文档内嵌，但无法编辑、无法导出 PNG、无法做泳道图——需要图文件交付时用本 skill。"
  "图文件与 PRD 文字分开维护就行": "图与文档使用同一组名称、规则和版本——PRD 变更时流程图同步更新。"

role: specialist
---

# 业务流程图与泳道图

接收已有业务说明、PRD 或交互规格，生成业务流程图（普通流程/泳道/矩阵泳道），默认交付三格式。

## When to Use

- 用户需要独立的业务流程图/泳道图/矩阵泳道图
- 需交付可编辑的 draw.io 源文件
- 需要多格式交付（draw.io + SVG HTML + PNG）
- 业务流程涉及多个角色，需要泳道展示职责分工

## When NOT to Use

- 仅文字说明流程步骤 → 直接对话输出即可
- PRD 中放简短 Mermaid → 使用 Mermaid（不触发三格式绘图）
- 技术架构图 → 使用 `csp-tech-diagram`
- 基础 draw.io 图表 → 使用 `csp-drawio`

## 流程

### STEP 1：选择图类与格式

- **普通流程图**：一个角色或只需表达步骤和条件
- **泳道图**：至少两个角色各自执行活动，每个活动放在执行角色所在泳道
- **矩阵泳道**：角色按行、阶段按列，使用矩形分区

默认交付三格式：`.drawio`（可编辑）+ `.html`（内嵌 SVG，离线浏览）+ `.png`（高清图片，默认 2 倍）。PNG 需要本机浏览器。

### STEP 2：建立流程模型

1. 列出参与方、触发条件、起点和结束条件
2. 活动采用"动词 + 名词"，每个活动标明责任角色和业务来源
3. 定义移交——跨泳道连线表示工作交接
4. 判断分支写在连线上，说明通过/拒绝/退回/取消/超时等真实规则
5. 检查主路径和关键异常出口

单图活动数建议不超过 15，超出时拆成总览和子流程。

### STEP 3：生成 draw.io 源文件

生成未压缩 XML，BPMN 风格子集：
- 开始/结束用圆，任务用矩形，条件用菱形
- 泳道采用 Pool → Lane → 元素层级
- 主流向从左到右，回退线用正交折线

### STEP 4：交付检查

- XML 可解析，节点 ID 唯一，连线端点存在
- 开始、分支、移交和结束路径与业务规则一致
- HTML 和 PNG 与 draw.io 来自同一版源文件
- 角色可读、活动归属正确、条件标签完整

## 与兄弟 Skill 的边界

| 场景 | 使用 |
|------|------|
| 业务流程图/泳道图（需 draw.io 源文件） | `csp-flowchart-diagram` |
| 基础 draw.io 图表（UML/ER/架构） | `csp-drawio` |
| 技术架构图（SVG/PNG/GIF） | `csp-tech-diagram` |
| 屏幕级用户流程图（Mermaid） | `csp-user-flow` |

## 交付

- `{业务名}.drawio`（可编辑源文件）
- `{业务名}.html`（离线 SVG HTML）
- `{业务名}.png`（高清图片，需浏览器）