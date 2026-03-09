import logging
import uuid

logger = logging.getLogger(__name__)

# 尝试导入 python-alipay-sdk, 如果未安装则跳过
try:
    from alipay import AliPay
    HAS_ALIPAY = True
except ImportError:
    HAS_ALIPAY = False
    logger.warning("python-alipay-sdk 未安装，支付宝功能将不可用")

from app.config import ALIPAY


class AlipayService:
    def __init__(self):
        self.alipay = None
        self.mock_mode = True
        if not HAS_ALIPAY:
            return

        app_id = ALIPAY.get("app_id", "")
        private_key_path = ALIPAY.get("private_key_path", "")
        public_key_path = ALIPAY.get("alipay_public_key_path", "")

        if not app_id or not private_key_path or not public_key_path:
            logger.info("支付宝配置为空，跳过初始化")
            return

        try:
            with open(private_key_path) as f:
                private_key = f.read()
            with open(public_key_path) as f:
                public_key = f.read()

            self.alipay = AliPay(
                appid=app_id,
                app_notify_url=None,
                app_private_key_string=private_key,
                alipay_public_key_string=public_key,
                sign_type="RSA2",
                debug=ALIPAY.get("debug", False)
            )
            self.mock_mode = False
        except Exception as e:
            logger.error(f"Alipay init failed: {e}")
            self.alipay = None
            self.mock_mode = True

    def pay_with_auth_code(self, out_trade_no: str, auth_code: str, total_amount: float, subject: str):
        """支付宝当面付：B扫C"""
        if self.mock_mode:
            if "invalid" in auth_code:
                return {"status": "fail", "msg": "支付宝余额不足或其它异常"}
            return {
                "status": "success",
                "trade_no": f"ALI{uuid.uuid4().hex[:12].upper()}"
            }

        if not self.alipay:
            return {"status": "fail", "msg": "支付宝未配置或 SDK 未安装"}

        try:
            result = self.alipay.api_alipay_trade_pay(
                out_trade_no=out_trade_no,
                scene="bar_code",
                auth_code=auth_code,
                subject=subject,
                total_amount=total_amount
            )

            if result.get("code") == "10000":
                return {"status": "success", "trade_no": result.get("trade_no")}
            else:
                return {"status": "fail", "msg": result.get("sub_msg", "支付失败")}
        except Exception as e:
            logger.error(f"Alipay pay error: {e}")
            return {"status": "error", "msg": str(e)}


alipay_service = AlipayService()
