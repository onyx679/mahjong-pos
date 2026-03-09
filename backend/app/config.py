import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

DATABASE_URL = f"sqlite:///{DATA_DIR / 'pos.db'}"

# 微信支付配置 (针对付款码刷卡支付，使用APIv2证书及参数)
WECHAT_PAY = {
    "mch_id": "",           # 微信支付商户号 (如 160000xxxx)
    "appid": "",            # 绑定的公众号或小程序 appid
    "api_key": "",          # 商户平台的 APIv2 密钥(32位字符串)
    "debug": False          # True 为测试模拟跳过实际扣款，False 为正式扣款
}

# 支付宝配置
ALIPAY = {
    "app_id": "",                 # 支付宝应用ID (如 2021000xxx)
    "private_key_path": "",       # 应用私钥文件路径 (支持绝对路径，例如 C:/certs/alipay_private_key.pem)
    "alipay_public_key_path": "", # 支付宝公钥文件路径
    "debug": False                # True 为沙箱测试，False 为正式生产真实扣款
}

# 服务配置
HOST = "0.0.0.0"
PORT = 8000
