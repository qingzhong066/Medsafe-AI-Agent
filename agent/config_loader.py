"""
配置加载器 - 从 config.yaml 读取配置
"""

import yaml
from pathlib import Path


# 加载配置文件
config_file = Path(__file__).parent.parent / "config.yaml"

if config_file.exists():
    with open(config_file, 'r', encoding='utf-8') as f:
        CONFIG = yaml.safe_load(f)
    print(f"[OK] 已加载配置: {config_file.name}")
else:
    print(f"[WARNING] 未找到 {config_file}")
    CONFIG = {}


# 便捷访问函数
def get(key_path, default=None):
    """获取配置值，如 get('agent.debug')"""
    keys = key_path.split('.')
    value = CONFIG
    for key in keys:
        if isinstance(value, dict) and key in value:
            value = value[key]
        else:
            return default
    return value


# 测试
if __name__ == "__main__":
    print("\n配置测试:")
    print(f"  Agent Debug: {get('agent.debug')}")
    print(f"  OpenAI Model: {get('openai.model')}")
    print(f"  Enable Reflection: {get('agent.enable_reflection')}")
