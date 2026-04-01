"""
segment_strategy.py - 消费者分层运营策略

按rfm_segment输出分层策略：
输出：touch_channel, offer, timing, copy_template, priority
"""

import pandas as pd


SEGMENT_STRATEGY = {
    "高价值VIP": {
        "touch_channel": "专属客服+App推送",
        "offer": "新品优先体验权益，专属折扣与礼品",
        "timing": "每月主动联系1次",
        "copy_template": "尊敬的VIP会员，感谢您的长期信赖！专属新品已上线，您享有优先体验资格，点击查看您的专属权益。",
        "priority": "P0",
    },
    "潜力用户": {
        "touch_channel": "短信+App推送",
        "offer": "满200减30优惠券",
        "timing": "购买后14天触发",
        "copy_template": "Hi！您上次购买后14天了，我们为您准备了满200减30专属优惠券，限时7天，快来选购吧～",
        "priority": "P1",
    },
    "一般活跃": {
        "touch_channel": "App推送+邮件",
        "offer": "9折小额优惠券",
        "timing": "每两周推送1次",
        "copy_template": "发现好物，专属9折！精选商品等您来挑，优惠券有效期7天，点击领取～",
        "priority": "P2",
    },
    "沉默用户": {
        "touch_channel": "短信",
        "offer": "8折唤醒券（7天有效）",
        "timing": "沉默30天触发",
        "copy_template": "好久不见，我们想你了！专属8折唤醒券已到账，7天内有效，快来逛逛有什么新变化吧～",
        "priority": "P1",
    },
    "流失预警": {
        "touch_channel": "短信+人工外呼",
        "offer": "7折挽留券（3天有效）",
        "timing": "60天未购触发",
        "copy_template": "亲爱的朋友，您已有60天没来了，我们非常想念您！现送上7折专属挽留券，仅3天有效，欢迎回来～",
        "priority": "P0",
    },
    "已流失": {
        "touch_channel": "节日短信",
        "offer": "65折重激活券",
        "timing": "节日/周年触发",
        "copy_template": "节日快乐！感谢您曾经的支持，特此送上65折重激活专属券，期待与您重逢，随时欢迎回来～",
        "priority": "P2",
    },
}


def assign_segment_strategy(df: pd.DataFrame) -> pd.DataFrame:
    """根据rfm_segment分配分层运营策略"""
    df = df.copy()

    default_strategy = {
        "touch_channel": "App推送",
        "offer": "通用优惠券",
        "timing": "按需触发",
        "copy_template": "感谢您的支持，专属优惠等您来领取～",
        "priority": "P3",
    }

    for col in ["touch_channel", "offer", "timing", "copy_template", "priority"]:
        df[col] = df["rfm_segment"].apply(
            lambda seg: SEGMENT_STRATEGY.get(seg, default_strategy)[col]
        )

    return df
