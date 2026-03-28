# Agent Billing Gateway - AI Agent变现中间层

为数字员工产品提供统一的计费、追踪和Affiliate变现能力。

## 功能

- 📦 产品注册表 — 统一管理6个AI产品目录
- 🔗 Affiliate链接生成 — 带追踪的推广链接
- 📊 点击/转化追踪 — 实时统计推广效果
- 💰 佣金计算 — 自动计算Affiliate佣金
- 📈 管理面板 — /dashboard 可视化数据

## API

| 端点 | 方法 | 说明 |
|------|------|------|
| /api/products | GET | 产品列表 |
| /api/affiliate/:id | GET | 生成Affiliate链接 |
| /track/:link_id | GET | 点击追踪(自动跳转) |
| /api/stats | GET | 全局统计 |
| /api/stats/:id | GET | 产品统计 |
| /api/conversion | POST | 记录转化 |
| /dashboard | GET | 管理面板 |

## 部署

```bash
vercel --prod
```

## 产品

| 产品 | 月费 | 佣金率 |
|------|------|--------|
| 催催通 | ¥99/月 | 20% |
| AI Receptionist | ¥299/月 | 20% |
| 合规Forge | ¥149/月 | 15% |
| PricePrompter | ¥199/月 | 20% |
| VetClaw | ¥199/月 | 20% |
| LegalConsult AI | ¥249/月 | 15% |
