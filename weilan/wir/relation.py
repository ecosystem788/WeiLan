"""
WIR - 关系模块
"""
from dataclasses import dataclass


@dataclass
class WIRRelation:
    """WIR关系基础结构"""
    id: str
    source: str
    target: str
