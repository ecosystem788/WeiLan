"""
WIR - 对象模块
"""
from dataclasses import dataclass


@dataclass
class WIRObject:
    """WIR对象基础结构"""
    id: str
    name: str
