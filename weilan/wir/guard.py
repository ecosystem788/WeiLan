"""
WIR - 守卫模块
"""
from dataclasses import dataclass


@dataclass
class WIRGuard:
    """WIR守卫基础结构"""
    id: str
    condition: str
