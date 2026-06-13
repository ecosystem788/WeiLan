"""Segmentation lexicon for the 20.8a honest tokenizer.

Honesty contract:

This lexicon carries word boundaries only. It must never contain corpus
annotation fields, role assignments, part-of-speech labels, or any
per-corpus-item knowledge. Adding a word here is dictionary curation; adding
a label here is answer injection and invalidates every result downstream of
20.8a. The isolation is machine-checked by the 20.8a verifier, which scans
this module's source for annotation field names.

The lexicon is intentionally small and covers the current working vocabulary.
Out-of-lexicon characters fall back to single-character tokens in the
tokenizer; they do not fail the pipeline.
"""

from typing import FrozenSet

LEXICON_VERSION = "zh_lexicon_20_8a.v1"

WORDS: FrozenSet[str] = frozenset({
    # multi-character words
    "苹果", "桌上", "一个", "红色", "小孩", "拿起", "这个", "颜色",
    "看起来", "一只", "路人", "咬伤", "那个", "反咬", "水果", "好吃",
    "这种", "汁水", "果园", "成熟", "公司", "发布", "手机", "股价",
    "上涨", "芯片", "下雨", "导致", "地面", "雨水", "因为", "路面",
    "潮湿", "说明", "可能", "推测", "看到", "他们", "判断", "火车",
    "准点", "到站", "音乐会", "今晚", "开始", "杯子", "放进", "柜子",
    "老师", "检查", "作业", "灯光", "照亮", "房间", "邮递员", "送来",
    "包裹",
    # single-character words
    "红", "放", "在", "有", "很", "发", "是", "的", "狗", "咬", "人",
    "了", "把", "多", "里", "新", "被", "不", "甜", "湿", "让", "变",
    "刚", "下", "过", "雨",
    # M1 generalization probe vocabulary (segmentation only, no labels)
    "猫", "抓", "鼠", "牛", "羊", "撞伤", "叶子", "绿", "天", "蓝",
    "石头", "重", "地震", "房子", "倒", "下雪", "白", "风", "门", "吹开",
    # M3f learning-corpus vocabulary (segmentation only, no labels)
    "农夫", "医生", "司机", "工人", "货车", "绳子", "关上", "装满",
    "打翻", "淹没", "压坏", "刮倒", "一条",
    "鱼", "鸟", "树", "桥", "船", "马", "锅", "水", "草", "花", "窗",
    "信", "米", "光", "吃", "喝", "追", "推", "修", "洗", "搬", "种",
    "大", "高", "长", "干", "亮", "黑", "苦", "三", "十", "雪", "小",
    # M5b interrogatives (segmentation only; closed-class status lives in
    # the marker lexicon)
    "谁", "什么", "哪个", "吗",
})

MAX_WORD_LENGTH: int = max(len(word) for word in WORDS)

__all__ = ["LEXICON_VERSION", "MAX_WORD_LENGTH", "WORDS"]
