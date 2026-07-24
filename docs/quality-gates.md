# 12 道质量门(3 阶段 × 4 类型)

> AHE 自演化 Harness 的核心 enforcement 机制

## 概览

```
┌─────────────┐
│ Pre-Gates   │  4 道门 — 动作执行前
│ (4)         │
├─────────────┤
│ Mid-Gates   │  4 道门 — 动作执行中
│ (4)         │
├─────────────┤
│ Post-Gates  │  4 道门 — 动作执行后
│ (4)         │
└─────────────┘
```

## 一、Pre-Gates(动作执行前)

### 1. syntax_valid
- **触发**:任何代码修改
- **检查**:语法错误、import 错误、缩进错误
- **失败处理**:阻塞,提示修复
- **超时**:5s

### 2. secrets_scan
- **触发**:任何代码提交前
- **检查**:API key、密码、token、私钥
- **失败处理**:**Lockdown 阻塞**
- **超时**:5s

### 3. format_check
- **触发**:任何代码改动后
- **检查**:PEP 8 / ESLint / 项目特定格式
- **失败处理**:warn(可继续)
- **超时**:10s

### 4. dep_audit
- **触发**:新增 import 后
- **检查**:依赖安全漏洞、版本兼容性
- **失败处理**:warn
- **超时**:15s

## 二、Mid-Gates(动作执行中)

### 5. feedforward
- **触发**:任何"修改类"动作
- **检查**:是否完成前置分析?是否走 4 阶段调试法?
- **失败处理**:**Lockdown 阻塞**
- **超时**:N/A(检查 prompt 内容)

### 6. quality_lock
- **触发**:长任务(> 5 分钟)
- **检查**:进度是否合理?是否走捷径?
- **失败处理**:warn + 强制 quality check
- **超时**:N/A

### 7. routing_check
- **触发**:URL 工具调用
- **检查**:是否按 routing table 选择工具?
- **失败处理**:warn + 提示正确工具
- **超时**:N/A

### 8. model_tier
- **触发**:每次任务启动
- **检查**:模型能力与任务匹配?
- **失败处理**:自动升级到更高 tier
- **超时**:N/A

## 三、Post-Gates(动作执行后)

### 9. test_pass
- **触发**:声称完成时
- **检查**:所有测试通过?
- **失败处理**:**Lockdown 阻塞**
- **超时**:60s

### 10. coverage_min
- **触发**:代码改动后
- **检查**:测试覆盖率 ≥ 项目阈值(默认 80%)
- **失败处理**:warn
- **超时**:30s

### 11. rollback_ready
- **触发**:生产部署前
- **检查**:回滚方案已记录?
- **失败处理**:**Lockdown 阻塞**
- **超时**:N/A

### 12. audit_log
- **触发**:任何 enforcement
- **检查**:日志完整写入?
- **失败处理**:warn(可能丢失数据)
- **超时**:5s

## 配置示例

```yaml
quality_gates:
  pre:
    - name: syntax_valid
      enforcement: P0
      timeout: 5s
      on_fail: block
    - name: secrets_scan
      enforcement: P0
      timeout: 5s
      on_fail: lockdown
    - name: format_check
      enforcement: P2
      timeout: 10s
      on_fail: warn
    - name: dep_audit
      enforcement: P1
      timeout: 15s
      on_fail: warn
  
  mid:
    - name: feedforward
      enforcement: P0
      on_fail: lockdown
    - name: quality_lock
      enforcement: P1
      on_fail: warn
    - name: routing_check
      enforcement: P1
      on_fail: warn
    - name: model_tier
      enforcement: P1
      on_fail: auto_upgrade
  
  post:
    - name: test_pass
      enforcement: P0
      timeout: 60s
      on_fail: lockdown
    - name: coverage_min
      enforcement: P2
      threshold: 80
      on_fail: warn
    - name: rollback_ready
      enforcement: P0
      on_fail: lockdown
    - name: audit_log
      enforcement: P1
      on_fail: warn
```

## 性能数据(来自 UW 落地)

| 指标 | 12 道全开 | 3 道核心 | 备注 |
|------|----------|----------|------|
| 单次任务耗时 | +30 分钟 | +3 分钟 | 渐进启用 |
| 假完成率 | 0% | 0% | 核心 3 门就够 |
| 客户问题率 | 0.5% | 2% | 全开更稳 |
| 模型放弃率 | 30% | 0% | 慢门导致放弃 |

**推荐**:PoC 阶段开 3 道核心(1+2+9),生产环境全开 12 道。
