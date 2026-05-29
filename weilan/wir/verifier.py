"""
WIR - 验证器模块
"""
from dataclasses import dataclass


@dataclass
class WIRVerifier:
    """WIR验证器基础结构"""
    id: str
    rule: str
