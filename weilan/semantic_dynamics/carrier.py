"""
微澜语义动力学 - 载体模块
"""
from dataclasses import dataclass


@dataclass
class SemanticCarrier:
    """语义动力学载体基础"""
    id: str
    content: str
