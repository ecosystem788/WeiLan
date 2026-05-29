"""
微澜核心 - 守卫模块
"""
from dataclasses import dataclass


@dataclass
class Guard:
    """守卫基础结构"""
    id: str
    rule: str
