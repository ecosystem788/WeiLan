"""
WIR - 转储模块
"""
from dataclasses import dataclass


@dataclass
class WIRDump:
    """WIR转储基础结构"""
    id: str
    data: dict
