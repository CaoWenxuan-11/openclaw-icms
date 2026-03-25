#!/usr/bin/env python3
"""
OpenClaw ICMS - Intelligent Context Management System

Author: 曹文轩 (Cao Wenxuan)
Email: caowenxuan@shhxhnet.com
License: MIT
"""

__version__ = "1.0.0"
__author__ = "曹文轩 (Cao Wenxuan)"
__email__ = "caowenxuan@shhxhnet.com"

from .core import ContextManager, remember, recall
from .bridge import OpenClawBridge

__all__ = ['ContextManager', 'remember', 'recall', 'OpenClawBridge']
