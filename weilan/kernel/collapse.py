"""
微澜核心 - 坍缩模块
"""
from dataclasses import dataclass


@dataclass
class Collapse:
    """坍缩基础结构"""
    id: str
    target: str
