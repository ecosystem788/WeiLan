"""
微澜核心 - 存在性模块
"""
from dataclasses import dataclass


@dataclass
class Existence:
    """存在性基础结构"""
    id: str
    timestamp: float
