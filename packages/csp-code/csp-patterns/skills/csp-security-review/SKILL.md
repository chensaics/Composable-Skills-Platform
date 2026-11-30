---
name: csp-security-review
description: >
  Use this skill when adding authentication, handling user input, working with secrets, creating API endpoints, or implementing payment/sensitive features. Provides comprehensive security checklist and patterns.
layer: 3
category: patterns
phase: review
domain: security
scope: review
tools: [Read, Grep, Glob]
version: "1.0.0"
role: specialist
---

**Remember**: Security is not optional. One vulnerability can compromise the entire platform. When in doubt, err on the side of caution.

---

## STRIDE 威胁建模快速表

在加固之前,先花 5 分钟像攻击者一样思考:

### 1. 映射信任边界

不信任数据从哪里进入系统?HTTP 请求、表单字段、文件上传、webhook、第三方 API、消息队列、**LLM 输出**。每个边界都是攻击面。

### 2. 命名资产

什么值得偷或破坏?凭证、PII、支付数据、管理员操作、资金流动。

### 3. 对每个边界运行 STRIDE

| 威胁 | 问自己 | 典型缓解措施 |
|------|--------|--------------|
| **S**poofing (仿冒) | 谁能假装是别人? | 强认证、MFA、证书固定 |
| **T**ampering (篡改) | 数据能在传输中被改吗? | TLS、签名、完整性校验 |
| **R**epudiation (抵赖) | 用户能否认操作吗? | 审计日志、数字签名 |
| **I**nformation Disclosure (信息泄露) | 谁能看到不该看的数据? | 加密、访问控制、数据脱敏 |
| **D**enial of Service (拒绝服务) | 什么能压垮系统? | 限流、队列、自动扩缩容 |
| **E**levation of Privilege (提权) | 普通用户能成为管理员吗? | 最小权限、输入验证、沙箱 |

## Authorization Drift Detection — 前后端权限逻辑交叉验证（T0-8）

> STRIDE 威胁建模之外，必须验证前后端授权逻辑一致。前端 role guard 和后端 permission decorator 的漂移是反复出现的缺陷模式。

### 交叉验证步骤

1. **提取前端权限边界**：扫描所有 `role !== "admin"` / `requireRole([])` / `effectiveRole` 提升逻辑 → 输出 `{roles, elevation, blocked_routes}`
2. **提取后端权限边界**：扫描所有 `@require_role()` / `Depends(get_current_user)` / `role == "admin"` 窄检查 → 输出 `{roles, elevation, protected_endpoints}`
3. **Diff 裁决**：
   - 角色集不对称 → **BLOCKED**（前后端对"有哪些角色"理解不同）
   - 提升规则不对称 → **BLOCKED**（如后端提升 operator，前端只提升 admin → operator 用户被挡）
   - 窄检查遗漏 → **BLOCKED**（`role == "admin"` 不识别 super_admin）
   - 受保护端点 vs 受保护路由不一致 → **BLOCKED**

### 复盘实证（H2 2026）

| 缺陷 | 症状 | 根因 |
|------|------|------|
| Solo user 提升漂移 | operator 用户被前端挡在管理功能外 | 后端提升 operator→owner，前端只提升 admin |
| 窄角色检查 | super_admin 被挡在 /users API 外 | `role == "admin"` 不识别 super_admin |
| 散落权限逻辑 | 3 个文件各有一套 admin 判断 | 无统一 auth module |

### 威胁建模输出模板

```markdown
## 威胁模型: [功能名称]

### 信任边界
- [ ] HTTP 请求 → 应用层
- [ ] 用户输入 → 数据库
- [ ] 第三方 API → 内部服务

### 资产
- [ ] 用户凭证
- [ ] 个人身份信息 (PII)
- [ ] 支付数据

### STRIDE 分析
| 威胁 | 风险等级 | 缓解措施 | 状态 |
|------|----------|----------|------|
| Spoofing | 高 | OAuth 2.0 + MFA | ✅ 已实现 |
| Tampering | 中 | TLS 1.3 + HMAC | ✅ 已实现 |
| ... | ... | ... | ... |
```
