import logging
import uuid
import time

logger = logging.getLogger(__name__)

try:
    from wechatpy import WeChatPay
    HAS_WECHATPAY = True
except ImportError:
    HAS_WECHATPAY = False
    logger.warning("wechatpy 未安装，微信支付功能将不可用")

from app.config import WECHAT_PAY

class WechatService:
    def __init__(self):
        self.wxpay = None
        self.mock_mode = True
        if not HAS_WECHATPAY:
            return

        mch_id = WECHAT_PAY.get("mch_id", "")
        appid = WECHAT_PAY.get("appid", "")
        api_key = WECHAT_PAY.get("api_key", "")

        if not mch_id or not appid or not api_key:
            logger.info("微信支付配置为空，跳过初始化")
            return

        try:
            self.wxpay = WeChatPay(
                appid=appid,
                api_key=api_key,
                mch_id=mch_id,
            )
            self.mock_mode = WECHAT_PAY.get("debug", False)
        except Exception as e:
            logger.error(f"WechatPay init failed: {e}")
            self.wxpay = None
            self.mock_mode = True

    def pay_with_auth_code(self, out_trade_no: str, auth_code: str, total_amount: float, description: str):
        """微信支付：付款码支付 (B扫C)"""
        if self.mock_mode:
            logger.info(f"Wechat Pay Mock: {out_trade_no}, amount: {total_amount}")
            if "invalid" in auth_code:
                return {"status": "fail", "msg": "微信余额不足或其它异常"}
            return {
                "status": "success", 
                "trade_no": f"WX{uuid.uuid4().hex[:12].upper()}"
            }

        if not self.wxpay:
            return {"status": "fail", "msg": "微信未配置或 SDK 未安装"}

        try:
            # 微信以分为单位计算
            total_fee = int(round(total_amount * 100))
            
            # https://pay.weixin.qq.com/wiki/doc/api/micropay.php?chapter=9_10&index=1
            result = self.wxpay.micropay.create(
                body=description,
                out_trade_no=out_trade_no,
                total_fee=total_fee,
                auth_code=auth_code,
                spbill_create_ip="127.0.0.1"
            )
            
            if result.get("return_code") == "SUCCESS" and result.get("result_code") == "SUCCESS":
                return {
                    "status": "success", 
                    "trade_no": result.get("transaction_id")
                }
            else:
                msg = result.get("err_code_des", result.get("return_msg", "支付异常"))
                return {"status": "fail", "msg": msg}
        except Exception as e:
            logger.error(f"Wechat pay error: {e}")
            return {"status": "error", "msg": str(e)}

wechat_service = WechatService()
