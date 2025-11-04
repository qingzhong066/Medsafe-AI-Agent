"""
Answer模块 - 答案生成和格式化
"""

from .format import (
    format_list_with_markers,
    generate_answer_with_references,
    call_openai_api
)
from .config import (
    OPENAI_API_KEY,
    OPENAI_MODEL,
    get_openai_config,
    check_api_key
)

__all__ = [
    'format_list_with_markers',
    'generate_answer_with_references',
    'call_openai_api',
    'OPENAI_API_KEY',
    'OPENAI_MODEL',
    'get_openai_config',
    'check_api_key'
]
