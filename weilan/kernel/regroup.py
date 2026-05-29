"""
微澜核心 - 重组模块
"""
from dataclasses import dataclass


@dataclass
class Regroup:
    """重组基础结构"""
    id: str
    members: list
