"""
WIR - 操作符模块
"""
from dataclasses import dataclass


@dataclass
class WIROperator:
    """WIR操作符基础结构"""
    id: str
    operation: str
