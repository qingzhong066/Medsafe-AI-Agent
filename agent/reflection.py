"""
反思模块 - Reflection Module
在收集初始信息后，分析是否需要进一步扩展查询
"""

import json
import os
import sys
from typing import List, Dict, Any, Optional
from openai import OpenAI

# 添加路径以导入config模块
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.append(parent_dir)

from answer.config import OPENAI_API_KEY
from agent.config_loader import get


class ReflectorConfig:
    """Reflector 配置类"""
    OPENAI_API_KEY = get('openai.api_key', OPENAI_API_KEY)
    REFLECTION_MODEL = get('openai.reflection_model', 'gpt-4o')
    REFLECTION_TEMPERATURE = get('openai.reflection_temperature', 0.3)


class Reflector:
    """反思器：分析已有信息并判断是否需要进一步查询"""

    REFLECTION_PROMPT_TEMPLATE = '''
你是一个专业的药物相互作用检查助手的反思模块。请完成以下任务：
1. 分析用户的原始查询：{query}
2. 结合当前已经收集的信息，判断是否需要进一步检索或补充证据

## 已有资料
{memory}

## 可用工具
1. **本地文档搜索**：查询本地药物说明书、风险清单、相互作用知识库等权威资料
2. **网络搜索**：获取最新指南、药监机构更新、临床研究或本地库未覆盖的药物信息

## 工具选择提示
- 常见药物的基础属性、适应症、不良反应、相互作用 → 优先使用"本地文档搜索"
- 新上市药物、罕见用药场景、最新监管通告或科研结果 → 使用"网络搜索"

## 扩展规则
- 最多提出3个新的检索动作，每个动作的查询应聚焦单一问题
- 如现有资料已充分回答用户问题，直接返回空数组
- 查询语句应简洁、专业，避免闲聊或多问句合并

## 输出格式
返回一个JSON对象：
```json
{{
  "reason": "说明是否需要扩展查询及原因",
  "result": [
    {{
      "action_name": "工具名称",
      "prompts": ["查询内容1", "查询内容2"]
    }}
  ]
}}
```

若无需扩展，请输出：{{"reason": "已有信息足以回答用户问题", "result": []}}
'''

    # OpenAI 配置（从 config.yaml 读取）
    OPENAI_API_KEY = get('openai.api_key', OPENAI_API_KEY)
    OPENAI_MODEL = get('openai.model', 'gpt-4o')
    TEMPERATURE = get('openai.reflection_temperature', 0.3)

    @classmethod
    def reflect(cls, user_query: str, memory: List[Dict[str, str]], debug: bool = True) -> Optional[List[Dict[str, Any]]]:
        """
        反思已有信息，判断是否需要进一步查询

        Args:
            user_query: 用户原始查询
            memory: 已收集的信息列表
            debug: 是否显示调试信息

        Returns:
            扩展计划列表，如果无需扩展则返回None或空列表
        """
        # 构建提示词
        prompt = cls.REFLECTION_PROMPT_TEMPLATE.format(
            query=user_query,
            memory=cls._format_memory(memory)
        )

        # 调用 OpenAI API
        client = OpenAI(api_key=ReflectorConfig.OPENAI_API_KEY)

        completion = client.chat.completions.create(
            model=ReflectorConfig.REFLECTION_MODEL,
            messages=[
                {'role': 'system', 'content': 'You are a helpful assistant. Follow examples and output valid JSON.'},
                {'role': 'user', 'content': prompt}
            ],
            response_format={"type": "json_object"},
            temperature=ReflectorConfig.REFLECTION_TEMPERATURE
        )

        result = completion.choices[0].message.content

        if debug:
            print("\n" + "=" * 60)
            print("反思模块输出:")
            print(result)
            print("=" * 60)

        # 解析 JSON
        try:
            json_obj = json.loads(result)
            structure_output = json_obj.get("result", [])
            reason = json_obj.get("reason", "").strip()

            if debug:
                if reason:
                    print(f"反思说明: {reason}")
                if structure_output:
                    print(f"反思结果: 需要进一步查询 {len(structure_output)} 个动作")
                else:
                    print("反思结果: 已有信息充足，无需进一步查询")
                print("=" * 60)

            return structure_output if structure_output else None

        except Exception as e:
            if debug:
                print(f"JSON解析失败: {e}")
                print("=" * 60)
            return None

    @staticmethod
    def _format_memory(memory: List[Dict[str, str]]) -> str:
        """格式化记忆内容为可读文本"""
        if not memory:
            return "暂无信息"

        formatted = []
        for i, item in enumerate(memory, 1):
            question = item.get("提问", "")
            answer = item.get("结果", "")
            formatted.append(f"{i}. 问题: {question}\n   答案: {answer}")

        return "\n\n".join(formatted)
