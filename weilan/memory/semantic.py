"""
微澜记忆 - 语义模块
"""
from dataclasses import dataclass


@dataclass
class MemorySemantic:
    """记忆语义基础"""
    id: str
    meaning: str
