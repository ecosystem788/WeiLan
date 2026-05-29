"""
WIR - 事件模块
"""
from dataclasses import dataclass


@dataclass
class WIREvent:
    """WIR事件基础结构"""
    id: str
    timestamp: float
