---
name: csp-html-prototype
description: "生成用于 UI 线框图和模型图的交互式 HTML 原型页面。支持移动端、桌面端和平板设备，并可采用高保真或低保真风格。当用户要求创建原型、线框图、模型图、页面设计或 UI 布局时使用。"
version: 0.5.0
layer: 3
category: patterns
phase: plan
domain: patterns
scope: design
tools: [Read, Write, Edit, Glob, Grep]
related_skills: [csp-user-flow, csp-design-concepts, csp-check, csp-edge, csp-flow-mobile]
role: specialist
---

# HTML Prototype Generator

快速生成可交互的 HTML 原型图，支持移动端/桌面端/平板端，支持高保真与低保真风格。

## 输入

```text
$ARGUMENTS
```

### 输入示例

```text
/html-prototype 
移动端高保真资助申请页：
1. 顶部：用户信息卡片，头像 + 姓名 + 账号
2. 中部：申请流程进度条（用户申报 → 平台审核 → 资金发放）
3. 底部：项目列表，包含"资助项目1"和"资助项目2"两个并列卡片，各有"立即申请"按钮
```



## 流程先行门控（先走通任务，再打磨界面）

**结构/流程未定 → 禁止直接画页面。** 先确认用户流，再生成原型：

1. 输入中无已确认流程时，先产出最小用户流：入口 → happy path → 决策分支 → 失败与恢复 → 取消/返回出口。**每条连线标注触发动作**，每个状态有出口（无死胡同）。多屏/复杂流程路由 `[[skill:csp-flow-web]]` / `[[skill:csp-flow-mobile]]`。
2. **保真度匹配问题，而非匹配进度**：结构/导航/分组未定 → `fidelity=low` 灰度线框；视觉层级/配色问题 → `fidelity=high` 静态 mockup；导航/输入/状态/恢复问题 → `fidelity=high` + 完整交互。
3. 一个流程只服务一个用户目标；宁深一条流，勿铺假产品。
4. 平台与受众约束从一开始就进入设计，不是美化后再补：移动端（输入/导航/拇指操作范围）、适老化（可读/容错/清晰反馈）、儿童（年龄/理解能力/家长角色）。
5. **用户催促或指定保真度不构成流程确认**；Step 3 的"描述足够明确→直接生成"仅指跳过追问，不豁免本门控。

## 执行流程

### Step 1：解析参数

从 `$ARGUMENTS` 或对话上下文中提取以下参数。未指定的使用默认值。

| 参数 | 说明 | 默认值 |
|------|------|--------|
| device | 设备类型：mobile / desktop / tablet | mobile |
| fidelity | 保真度：high（高保真真实配色）/ low（低保真灰白线框）| high |
| theme | 主题色（十六进制色值或色名） | #FF6600 |
| filename | 输出文件名 | prototype-{name}.html |

**设备尺寸规范：**
- mobile: 375×812（iPhone 标准）；触控目标 ≥44px；输入框字号 ≥16px（防 iOS 聚焦缩放）；底部安全区 34px；键盘弹起不得遮挡主操作
- tablet: 768×1024（iPad 标准）
- desktop: 1440×900（桌面标准）；主导航禁用汉堡菜单

**文件名规则：** 从需求中提取核心名词转为 kebab-case，并追加版本号后缀 `-v{N}`。
- 首次生成：扫描 `{{当前工作区}}/.csp/artifacts/prototype-html/` 目录下同名前缀文件，取最大版本号 +1；若无同名文件则从 `v1` 开始。
- 示例："骑士救助申请页" → `prototype-knight-rescue-v1.html`，再次生成 → `prototype-knight-rescue-v2.html`

### Step 2：确定输出路径

生成的 HTML 文件输出到当前工作区的 `.csp/artifacts/prototype-html` 目录。如果该目录不存在，则先创建：
```
{{当前工作区}}/.csp/artifacts/prototype-html/{filename}
```

### Step 3：上下文收集

- **描述足够明确**：直接生成（如"一个登录页，有账号密码输入框和登录按钮"）
- **涉及项目上下文**：先读取项目代码/接口/数据模型，用真实字段名生成（如"我们项目的骑士申请页"）
- **判断标准**：如果需求中包含"我们的"、"项目中的"、"现有的"等上下文引用词，先读代码

### Step 4：读取参考资源

1. 读取 `references/html-boilerplate.md` 获取 HTML 基础模板
2. 读取 `references/components.md` 获取可用的 UI 组件参考

### Step 5：生成 HTML

遵循以下规则生成单文件 HTML：

#### 5.1 基础规范
- **单文件**：所有 CSS 和 JS 内联，不依赖外部资源（CDN 图标库除外）
- **图标**：使用 Material Icons CDN `https://fonts.googleapis.com/icon?family=Material+Icons`
- **字体**：系统字体栈 `-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif`
- **占位图**：使用纯色块 + 图标代替，不引用外部图片 URL

#### 5.2 间距系统（借鉴 wireframe Skill）
```
4px  - 极紧凑（图标与文字间距）
8px  - 紧凑（列表项内部）
12px - 常规（元素间距）
16px - 宽松（卡片内边距）
24px - 区块间距
40px - 大区块分隔
```

#### 5.3 高保真模式（fidelity=high）
- 使用 theme 主题色 + 渐变 + 圆角(8px-16px) + 投影(box-shadow)
- 卡片式布局，真实配色方案
- 按钮有 hover 状态变化
- 使用 Material Icons 图标
- 占位图用渐变色块 + 居中图标表示

#### 5.4 低保真模式（fidelity=low）
- 黑白灰配色，仅用 #333 #666 #999 #ccc #f5f5f5 #fff
- 无圆角、无投影、无渐变
- 边框用 2px dashed #ccc
- 文本区域用灰色块占位
- 手绘风格字体（可选 'Comic Neue' CDN）
- **灰度线框硬约束**：真实标签与代表性文案（禁 lorem ipsum/匿名盒子）；图片一律"带标签的占位符"；注释仅用于暴露假设/待决问题；"刻意未完成 ≠ 粗糙"——间距、可读性、响应式仍须合格
- **多方案对比**：布局未定时给 2-3 个**结构性不同**的方向（导航模型/分组顺序/主操作位置/密度/总览vs分步），换色或微调卡片不算方向；每方向命名 + 一句 tradeoff，同文件内用键盘可操作的选择器切换

#### 5.5 响应式
- 使用 viewport meta 标签
- mobile 模式下 `max-width: 375px; margin: 0 auto;`
- desktop 模式下 `max-width: 1440px; margin: 0 auto;`
- 使用 flexbox / grid 布局

#### 5.6 交互能力
- Tab 切换：用纯 CSS 或少量 JS 实现
- 按钮点击：`onclick` 弹出简单 toast 或切换状态；涉及业务动作的 toast 必须带"演示数据"字样（如"预约成功（演示）"），不得伪装真实业务结果
- 折叠展开：用 `<details><summary>` 或 JS toggle
- 轮播/滑动：简单 CSS 动画即可，不要过度复杂

#### 5.7 原型交互完整性
- **先列状态表再编码**（验证流程时强制）：loading / empty / error / success / disabled / 领域态；异步动作必须有 loading + success + 失败恢复；集合必须考虑空态；禁用必须解释原因
- **省略即声明**：不硬塞无关状态，但省略的状态必须在交付时显式列出
- **返回保留输入**：从任何页面返回，已填内容不丢失；错误后不清空用户输入；失败可重试（error→ready）
- **无死按钮**：删除无行为控件；属于真实系统的动作"解释边界而非假装完成"
- **生产边界声明（无条件）**：文件含任何可点击动作 → 页首必须有横幅 `Interactive prototype · local sample data（未接后端）`；纯静态 mockup 须显式声明"静态 mockup，无交互"。原型中的"提交成功"不代表真实业务成功
- 对话框：可访问名 + 焦点圈闭 + Esc 关闭 + 焦点归还触发器；关键行为不藏 hover；尊重 prefers-reduced-motion

### Step 6：质量校验

生成后自检：
- [ ] 无外部图片引用（占位图用色块代替）
- [ ] 无未闭合标签
- [ ] 无 smart quotes（智能引号）出现在 HTML 属性中
- [ ] 间距系统一致（遵循 Step 5.2）
- [ ] mobile 模式下在 375px 宽度内不溢出
- [ ] 所有可点击元素有 `cursor: pointer`
- [ ] 低保真模式下无彩色元素
- [ ] 宽桌面 + 窄移动双宽度实测：阅读顺序/换行/无意外横向溢出
- [ ] 键盘走查：Tab/Shift+Tab/Enter/Space/Esc 全流程可达，焦点可见、转场后落位、对话框焦点归还
- [ ] 逐表面检查计算前景/背景色对比度（防深色区继承 body 色）；状态不只靠颜色区分
- [ ] 每条声明的点击路径实际走通（含失败→重试→成功）；保存类界面走 保存→刷新读回→失败恢复

**无浏览器工具时**：必须显式声明哪些检查未验证，不得以读源码替代实测；可路由 `[[skill:csp-playwright-ui-test]]` 取证。

### Step 7：输出与提示

1. 将 HTML 文件写入 `{{当前工作区}}/.csp/artifacts/prototype-html/` 目录（若目录不存在则先创建）
2. 告知用户文件路径，提示可在浏览器中直接打开预览
3. 询问是否需要调整

## 迭代修改规则

用户后续提出修改时：
- **读取现有 HTML 文件**，在其基础上修改，不要从零重写
- **保留用户已确认的部分**，仅修改指定区域
- **每次修改后**重新执行 Step 6 质量校验

## 状态覆盖（借鉴 Wireframe Creator）

当用户要求"生成完整状态"时，为关键组件生成多状态：
- **normal**：正常数据展示
- **empty**：空数据/无内容状态
- **loading**：加载中骨架屏
- **error**：异常/报错状态

每种状态生成为同一 HTML 文件中的不同 tab 或 section，方便对比。

## 原型调节面板（Tweaks，可选但推荐）

供评审现场切换假设，不用改代码重生成：
- 默认加 2-3 个调节项，面板最多 5-6 项；**离散选项不用 slider**；默认值即完成设计；localStorage 持久化
- 典型项：布局 A/B/C、数据量 5/20/100、状态 empty/loading/success/error、速度 0.5-2x
- 调节项只暴露设计假设，不暴露生产配置；面板本身标注"原型调节"

## 提示词模板

如果用户需求描述较模糊，引导用户补充以下信息：

```
请补充以下信息以生成更精准的原型：
1. 设备类型：移动端 / 桌面端 / 平板端？
2. 页面风格：高保真（接近真实 UI）/ 低保真（线框草图）？
3. 页面结构：请按区块描述，格式如下：
   - 区块1：[名称] - [包含的元素] - [交互行为]
   - 区块2：[名称] - [包含的元素] - [交互行为]
   ...
4. 特殊要求：主题色 / 品牌风格 / 参考页面？
```

## 快速示例

```
/html-prototype 

移动端高保真资助申请页：
1. 顶部：用户信息卡片，头像 + 姓名 + 账号
2. 中部：申请流程进度条（用户申报 → 平台审核 → 资金发放）
3. 底部：项目列表，包含"资助项目1"和"资助项目2"两个并列卡片，各有"立即申请"按钮
```
