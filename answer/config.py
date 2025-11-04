"""
配置文件
用于管理API密钥和其他配置信息
"""

import os
from dotenv import load_dotenv

# 加载.env文件中的环境变量
load_dotenv()

# ==================== API 密钥配置（统一管理） ====================

# OpenAI 配置
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')
OPENAI_MODEL = os.getenv('OPENAI_MODEL', 'gpt-4o')

# Serper 配置（网络搜索）
SERPER_API_KEY = os.getenv('SERPER_API_KEY', '')

# 其他配置
MAX_TOKENS = int(os.getenv('MAX_TOKENS', '2000'))
TEMPERATURE = float(os.getenv('TEMPERATURE', '0.7'))

# ==================== 安全检查 ====================

def _validate_api_keys():
    """在导入时验证关键API密钥是否已设置"""
    if not OPENAI_API_KEY:
        import warnings
        warnings.warn(
            f"⚠️  缺少 OpenAI API 密钥\n"
            f"请在 .env 文件中设置 OPENAI_API_KEY 环境变量。\n"
            f"参考 .env.example 文件查看配置示例。",
            UserWarning
        )

# 执行验证（仅在非测试环境）
if os.getenv('SKIP_API_KEY_CHECK') != 'true':
    _validate_api_keys()

def get_openai_config():
    """
    获取OpenAI配置
    
    Returns:
        dict: 包含API密钥和模型信息的字典
    """
    return {
        'api_key': OPENAI_API_KEY,
        'model': OPENAI_MODEL,
        'max_tokens': MAX_TOKENS,
        'temperature': TEMPERATURE
    }

def check_api_key():
    """
    检查API密钥是否已设置
    
    Returns:
        bool: 如果API密钥已设置返回True，否则返回False
    """
    return bool(OPENAI_API_KEY)

if __name__ == "__main__":
    print("=== 配置检查 ===")
    print(f"API密钥已设置: {check_api_key()}")
    if check_api_key():
        print(f"模型: {OPENAI_MODEL}")
        print(f"最大令牌数: {MAX_TOKENS}")
        print(f"温度: {TEMPERATURE}")
    else:
        print("请设置OPENAI_API_KEY环境变量或在.env文件中配置")
