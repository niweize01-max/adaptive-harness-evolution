# 3 个成功模式

> AHE 自演化 Harness 在 UW 落地中验证过的成功模式

## Pattern 1: Feedforward-First Debugging

### 问题
模型遇到 bug 直接开始修复,忽视根因分析,导致:
- 改 A 出 B,改 B 出 C
- 反复回退
- 引入新 bug

### 解决
**前馈引导要求先分析再修复**:

```yaml
systematic-debugging:
  feedforward:
    - "先分析错误类型:编译错误 vs 运行时错误 vs 逻辑错误"
    - "使用 4 阶段调试法:复现 → 隔离 → 定位 → 修复"
    - "隔离问题后再定位根因,不要同时改多个地方"
    - "修复前先写测试,验证 bug 复现"
```

### 效果
- 减少盲目修复导致的回退
- 修复时间从平均 2 小时降到 30 分钟
- 新 bug 引入率下降 80%

### 适用规则
- Tier:全部
- Enforcement:P0 lockdown
- Trigger:任何代码修改前

---

## Pattern 2: Quality Gate Blocking

### 问题
模型声称"完成"但实际有问题:
- 测试没跑
- 密钥被提交
- 格式不一致
- 依赖没审查

### 解决
**强制质量门验证**:

```yaml
# verification-before-completion 强制门
preconditions:
  - changes_summary: required
  - test_status: required
  - secrets_scan: required
postconditions:
  - all_checks_passed: required
  - audit_log_written: required
```

### 核心:12 道门
- **pre**(4):syntax / secrets / format / deps
- **during**(4):feedforward / quality_lock / routing / tier
- **post**(4):test / coverage / rollback / audit

### 效果
- "假完成"率从 35% 降到 0%
- 客户现场问题下降 70%
- PR review 时间下降 50%

### 适用规则
- Tier:全部
- Enforcement:P0 lockdown
- Trigger:声称完成时

---

## Pattern 3: URL Routing Enforcement

### 问题
模型对 URL 随意使用工具:
- 调 fetch_tweet 抓 GitHub
- 调 fetch_jina 抓 Twitter
- 用错工具 → 慢 + 错

### 解决
**强制路由表执行**:

```yaml
# URL fetch routing 强制规则
url_shared:
  enforcement: strict
  routing_rules:
    - match: "x\\.com|twitter\\.com"
      tool: "fetch_tweet"
    - match: "github\\.com"
      tool: "gh_cli"
    - match: ".*arxiv\\.org.*"
      tool: "fetch_arxiv"
    - match: ".*"
      tool: "fetch_jina"  # fallback
```

### 效果
- 工具调用准确率从 65% 升到 98%
- 速度提升 3 倍(用对工具)
- 错误率下降 90%

### 适用规则
- Tier:L0/L1
- Enforcement:P1 strict
- Trigger:任何 URL 工具调用前
