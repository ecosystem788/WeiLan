"""
WIR - 状态模块
"""
from dataclasses import dataclass


@dataclass
class WIRState:
    """WIR状态基础结构"""
    id: str
    value: str
