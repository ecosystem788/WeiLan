"""
微澜记忆 - 结构模块
"""
from dataclasses import dataclass


@dataclass
class MemoryStructure:
    """记忆结构基础"""
    id: str
    schema: dict
