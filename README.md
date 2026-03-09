# 麻将馆+副食小店 收银管理系统

本项目是一套专为麻将馆和小型副食店设计的单机收银系统。

## 🚀 快速启动

1.  **准备环境**: 确保已按照 `init_db.py` 完成数据库初始化。
2.  **前端编译**: 
    ```bash
    cd frontend
    npm install
    npm run build
    ```
    *后台会自动读取 `frontend/dist` 目录进行部署。*
3.  **运行项目**: 双击根目录下的 `start.bat`。

## 📦 核心功能

1.  **收银台 (副食)**: 
    - 扫码枪快速添加商品 (USB HID 模式)。
    - 支持手动选品、会员查询。
    - 微信/支付宝/现金/会员余额 支付。
2.  **桌台管理 (麻将)**:
    - 实时监控桌台状态 (开台中/空闲)。
    - **计费桌**: 自动计算开场基础费用。
    - **记账桌**: 支持场间增加烟酒零食消费，结账时统一汇总。
3.  **会员系统**:
    - 会员办卡、充值、余额抵扣、折扣价自动计算。
    - 详细的资金流水记录。
4.  **统计报表**:
    - 营收看板 (今日/累计)。
    - 历史订单明细审计。

## ⚙️ 支付配置

在 `backend/app/config.py` 中填写您的真实密钥：
- **支付宝**: `ALIPAY_APP_ID`, `ALIPAY_PRIVATE_KEY`, `ALIPAY_PUBLIC_KEY` (使用支付宝开放平台申请的公私钥)。
- **微信**: 本版本使用 Mock 模拟，如需真实接入请在 `wechat_service.py` 中补齐 API 签名逻辑。

## 🛠️ 技术选型
- **Backend**: FastAPI + SQLAlchemy 2.0 + SQLite
- **Frontend**: Vue 3 + Element Plus + Vite + Pinia
- **Payment**: Alipay Python SDK + Wechat Pay V3
