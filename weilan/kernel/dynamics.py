"""
微澜核心 - 动力学模块
"""
from dataclasses import dataclass


@dataclass
class Dynamics:
    """动力学基础结构"""
    id: str
    state: str
