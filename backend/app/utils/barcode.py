def detect_payment_type(auth_code: str) -> str:
    """根据付款码前缀识别支付平台。

    微信付款码: 10-15开头, 18位数字
    支付宝付款码: 25-30开头, 16-24位数字
    """
    if not auth_code or not auth_code.isdigit():
        return "unknown"
    prefix = int(auth_code[:2])
    length = len(auth_code)
    if 10 <= prefix <= 15 and length == 18:
        return "wechat"
    if 25 <= prefix <= 30 and 16 <= length <= 24:
        return "alipay"
    return "unknown"


def mask_auth_code(auth_code: str) -> str:
    """脱敏付款码，只保留前6后4位。"""
    if len(auth_code) <= 10:
        return auth_code
    return auth_code[:6] + "****" + auth_code[-4:]
