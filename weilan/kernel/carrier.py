"""
微澜核心 - 载体模块
"""
from dataclasses import dataclass


@dataclass
class Carrier:
    """载体基础结构"""
    id: str
    type: str
