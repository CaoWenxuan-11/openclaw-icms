"""
OpenClaw ICMS - Intelligent Context Management System

让 AI 助手永不失忆，Context 永远控制在 90% 以内
"""

__version__ = "2.0.0"
__author__ = "Cao Wenxuan"

from .hpms import HighPerformanceMemorySystem, get_memory_system
from .openclaw_bridge import get_memory_bridge, remember, recall

__all__ = [
    'HighPerformanceMemorySystem',
    'get_memory_system',
    'get_memory_bridge',
    'remember',
    'recall',
]
