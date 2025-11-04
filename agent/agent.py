"""
药物相互作用智能检查器 Agent - 完整版
集成规划、执行和答案生成的完整工作流
基于RAG和AI Agent技术的药物安全检查系统
"""

import os
import sys
import re
import json
from typing import List, Dict, Any, Optional
from openai import OpenAI

# 添加路径以导入config模块
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.append(parent_dir)

from answer.config import OPENAI_API_KEY
from agent.config_loader import get


# ==================== 配置管理 ====================

class AgentConfig:
    """Agent 配置类 - 所有配置从 config.yaml 读取"""

    # OpenAI 配置
    OPENAI_API_KEY = get('openai.api_key', OPENAI_API_KEY)

    # 多模型配置
    PLANNING_MODEL = get('openai.planning_model', 'gpt-4o')
    REFLECTION_MODEL = get('openai.reflection_model', 'gpt-4o')
    ANSWER_MODEL = get('openai.answer_model', 'gpt-4o')

    # 调试：打印配置加载结果
    print(f"[DEBUG] 配置加载完成: PLANNING_MODEL={PLANNING_MODEL}, REFLECTION_MODEL={REFLECTION_MODEL}, ANSWER_MODEL={ANSWER_MODEL}")

    PLANNING_TEMPERATURE = get('openai.planning_temperature', 0.3)
    REFLECTION_TEMPERATURE = get('openai.reflection_temperature', 0.3)
    ANSWER_TEMPERATURE = get('openai.answer_temperature', 1.0)

    # Agent 配置
    DEBUG = get('agent.debug', True)
    SHOW_REASONING = get('openai.show_reasoning', True)
    SHOW_USAGE = get('openai.show_usage', False)

    @classmethod
    def get_openai_client(cls) -> OpenAI:
        """获取 OpenAI 客户端（用于规划、反思和答案生成）"""
        return OpenAI(api_key=cls.OPENAI_API_KEY)
    
    @classmethod
    def get_effective_model(cls) -> str:
        """获取实际使用的模型名称"""
        return cls.ANSWER_MODEL


# ==================== 规划模块 ====================

class Planner:
    """规划器：分析用户查询并制定执行计划"""

    PLANNING_PROMPT_TEMPLATE = '''
你是一个专业的药物相互作用检查器的规划模块。你的任务是：
1. 分析用户的查询：{query}
2. 基于用户问题，决定使用哪个工具来查询信息（本地文档搜索或网络搜索）
3. 将用户的原始查询拆解或延伸为1-2个相关问题（注意：为了速度优化，请尽量精简查询数量）

## 可用工具
1. **本地文档搜索**：搜索本地药物数据库，包含：
   - FDA/CFDA批准的药品说明书
   - 常见处方药和OTC药物信息
   - 药物相互作用数据库
   - 用法用量、禁忌症、不良反应等标准信息

2. **网络搜索**：在互联网上搜索相关信息

## 工具选择规则

### 仅使用"本地文档搜索"（不需要网络搜索）的场景：
- ✅ 基础信息查询：生产企业、批准文号、注册证号、包装规格、有效期
- ✅ 标准说明书内容：适应症、禁忌症、用法用量、常见副作用
- ✅ 基本药理作用、药物成分、药物分类
- ✅ 单一药物的标准信息（非对比、非最新研究）

**原则：如果答案在药品说明书中有标准答案，只用本地搜索**

### 需要同时使用"网络搜索"的场景：
- 🔍 最新临床研究、案例报告（含"最新"、"2024"、"研究"等关键词）
- 🔍 真实世界用药经验、患者反馈（含"患者"、"效果"、"反馈"等关键词）
- 🔍 罕见药物、新上市药物、进口药物
- 🔍 药监局最新警告、监管更新
- 🔍 药物对比、替代方案、选择建议（含"对比"、"哪个更好"、"选择"等关键词）
- 🔍 复杂的药物相互作用（多药联用）

**原则：需要动态、非标准化、主观评价的信息才用网络搜索**

## prompt延伸的规则
- **第一个prompt必须是用户的原始查询**
- 对于基础信息查询（如生产企业、批准文号），**只生成1-2个相关问题**，避免过度扩展
- 对于复杂药物问题，可生成2-3个相关问题
- 本地检索侧重：说明书标准内容的不同角度
- 网络检索侧重：最新研究、临床案例、真实世界数据

## 输出格式
你的输出应该是一个JSON对象，包含一个result数组：

```json
{{
  "result": [
    {{
      "action_name": "工具名称",
      "prompts": [
        "用户原始查询",
        "拆解/延伸问题1",
        "拆解/延伸问题2",
        "拆解/延伸问题3"
      ]
    }}
  ]
}}
```

## 示例

### 示例1：单药副作用查询
用户：阿司匹林的副作用有哪些？

输出：
{{
  "result": [
    {{
      "action_name": "本地文档搜索",
      "prompts": [
        "阿司匹林的副作用有哪些？",
        "阿司匹林的常见不良反应和发生率是多少？",
        "阿司匹林的禁忌症和用药注意事项有哪些？",
        "哪些人群不适合服用阿司匹林？"
      ]
    }},
    {{
      "action_name": "网络搜索",
      "prompts": [
        "阿司匹林副作用最新临床报告",
        "阿司匹林不良反应真实世界数据和患者反馈",
        "阿司匹林严重副作用案例分析"
      ]
    }}
  ]
}}

### 示例2：药物相互作用查询
用户：阿司匹林和华法林可以一起服用吗？

输出：
{{
  "result": [
    {{
      "action_name": "本地文档搜索",
      "prompts": [
        "阿司匹林和华法林可以一起服用吗？",
        "阿司匹林和华法林的药物相互作用机制是什么？",
        "阿司匹林和华法林联用有什么风险？",
        "如何监测阿司匹林和华法林联用的安全性？"
      ]
    }},
    {{
      "action_name": "网络搜索",
      "prompts": [
        "阿司匹林和华法林联用临床案例",
        "阿司匹林华法林联用最新研究和用药指南",
        "抗凝药物联用注意事项"
      ]
    }}
  ]
}}

### 示例3：多药查询
用户：我在服用阿司匹林、氯吡格雷、阿托伐他汀，有什么风险？

输出：
{{
  "result": [
    {{
      "action_name": "本地文档搜索",
      "prompts": [
        "我在服用阿司匹林、氯吡格雷、阿托伐他汀，有什么风险？",
        "阿司匹林和氯吡格雷联用的药物相互作用",
        "阿托伐他汀与抗血小板药物的相互作用",
        "三联抗血小板治疗的出血风险评估"
      ]
    }},
    {{
      "action_name": "网络搜索",
      "prompts": [
        "阿司匹林氯吡格雷阿托伐他汀联用临床案例",
        "双联抗血小板联合他汀类药物最新指南",
        "心血管疾病联合用药风险管理"
      ]
    }}
  ]
}}

### 示例4：药物对比
用户：布洛芬和对乙酰氨基酚哪个更安全？

输出：
{{
  "result": [
    {{
      "action_name": "本地文档搜索",
      "prompts": [
        "布洛芬和对乙酰氨基酚哪个更安全？",
        "布洛芬的副作用和禁忌症有哪些？",
        "对乙酰氨基酚的副作用和禁忌症有哪些？",
        "布洛芬和对乙酰氨基酚的适用人群有什么区别？"
      ]
    }},
    {{
      "action_name": "网络搜索",
      "prompts": [
        "布洛芬对乙酰氨基酚安全性对比研究",
        "解热镇痛药选择指南",
        "布洛芬对乙酰氨基酚不良反应发生率对比"
      ]
    }}
  ]
}}

### 示例5：基础信息查询（仅本地搜索，查询数量少）
用户：生产企业

输出：
{{
  "result": [
    {{
      "action_name": "本地文档搜索",
      "prompts": [
        "生产企业",
        "药品生产企业的注册信息和地址"
      ]
    }}
  ]
}}

### 示例6：简单问候
用户：你好

输出：
{{"result": []}}

## 重要提示
- **第一个prompt必须是用户的原始查询**，不要修改或改写
- 后续prompts是对原始查询的拆解和延伸，要具体、有针对性
- **基础信息查询（生产企业、批准文号等）只生成1-2个问题，不使用网络搜索**
- 复杂药物问题本地搜索生成2-3个问题，网络搜索生成2-3个问题
- 对于药物相互作用、副作用等专业问题，才同时使用本地搜索和网络搜索

请务必按照上述示例格式输出JSON对象。
'''

    @staticmethod
    def plan(query: str, debug: bool = None) -> Optional[List[Dict[str, Any]]]:
        """
        生成执行计划

        Args:
            query: 用户查询
            debug: 是否显示调试信息（None表示使用全局配置）

        Returns:
            计划列表，如果无需工具则返回None或空列表
        """
        if debug is None:
            debug = AgentConfig.DEBUG

        # 构建提示词
        prompt = Planner.PLANNING_PROMPT_TEMPLATE.format(query=query)

        # 调用 OpenAI API
        client = AgentConfig.get_openai_client()

        completion = client.chat.completions.create(
            model=AgentConfig.PLANNING_MODEL,
            messages=[
                {'role': 'system', 'content': 'You are a helpful assistant. Follow examples and output valid JSON.'},
                {'role': 'user', 'content': prompt}
            ],
            response_format={"type": "json_object"},
            temperature=AgentConfig.PLANNING_TEMPERATURE
        )

        result = completion.choices[0].message.content

        if debug:
            print("=" * 60)
            print("规划模块输出:")
            print(result)
            print("=" * 60)

        # 解析 JSON
        try:
            json_obj = json.loads(result)
            structure_output = json_obj.get("result", [])

            if debug:
                print(f"解析结果: {len(structure_output) if structure_output else 0} 个动作")
                print("=" * 60)

            return structure_output if structure_output else None

        except Exception as e:
            if debug:
                print(f"JSON解析失败: {e}")
                print("=" * 60)
            return None


# ==================== 执行模块 ====================

class Executor:
    """执行器：执行搜索动作并收集结果"""

    # 工具函数引用（延迟导入）
    _rag_function = None
    _web_search_function = None

    @classmethod
    def set_tools(cls, rag_func, web_search_func):
        """设置搜索工具函数（依赖注入）"""
        cls._rag_function = rag_func
        cls._web_search_function = web_search_func

    @classmethod
    def _get_rag_function(cls):
        """获取本地搜索函数（延迟导入）"""
        if cls._rag_function is None:
            try:
                from retrieval.ragflow import rag
                cls._rag_function = rag
            except (ImportError, AttributeError):
                pass
        return cls._rag_function

    @classmethod
    def _get_web_search_function(cls):
        """获取网络搜索函数（延迟导入）"""
        if cls._web_search_function is None:
            try:
                from websearchflow.websearchflow import web_search_answer
                cls._web_search_function = web_search_answer
            except (ImportError, AttributeError):
                pass
        return cls._web_search_function

    @classmethod
    def execute_local_search(cls, prompt: str) -> tuple[str, List[Dict[str, Any]]]:
        """执行本地文档搜索"""
        rag_func = cls._get_rag_function()
        if rag_func is None:
            return "错误：无法导入本地搜索功能", []

        try:
            result = rag_func(prompt, show_references=True)
            # rag 返回 (formatted_references, answer, raw_references)
            if isinstance(result, tuple):
                if len(result) == 3:
                    formatted_references, answer, raw_references = result
                    # 返回格式化的引用文本（用于显示）和原始引用列表（用于引用信息收集）
                    return formatted_references, raw_references
                elif len(result) == 2:
                    # 兼容旧版本
                    references, answer = result
                    if isinstance(references, list):
                        return answer, references
                    return answer, []
            return str(result), []
        except Exception as e:
            return f"本地搜索失败: {str(e)}", []

    @classmethod
    def execute_web_search(cls, prompt: str) -> tuple[str, List[Dict[str, Any]]]:
        """执行网络搜索（包含向量检索，返回最相关内容和引用）"""
        try:
            from websearch.src.retrieval import web_retrieval
            import time

            print(f"[网络搜索] 开始搜索: {prompt[:50]}...")
            start_time = time.time()

            # 执行完整的网络检索流程：
            # 1. Serper API 搜索
            # 2. 爬取网页内容
            # 3. 分词并向量化
            # 4. 存入临时 ChromaDB
            # 5. 检索 Top-K 最相关文档
            web_results = web_retrieval(prompt)

            elapsed = time.time() - start_time
            print(f"[网络搜索] 检索完成，耗时: {elapsed:.2f}秒")

            if not web_results:
                print("[网络搜索] 未找到相关内容")
                return "未找到相关网络搜索结果", []

            print(f"[网络搜索] 获取到 {len(web_results)} 条最相关文档")

            # 构建引用列表（和本地搜索一样的格式）
            references = []
            result_texts = []

            for i, doc in enumerate(web_results[:5], 1):  # 取前5条最相关的
                if hasattr(doc, 'page_content'):
                    content = doc.page_content[:1500]  # 限制每条长度
                    url = doc.metadata.get('url', '未知来源') if hasattr(doc, 'metadata') else '未知来源'

                    # 添加到引用列表（结构化数据）
                    references.append({
                        'source': '网络搜索',
                        'content': content,
                        'url': url,  # 网络搜索特有：URL
                        'chunk_id': f'web_result_{i}'
                    })

                    # 添加到结果文本（用于显示）
                    result_texts.append(f"[网络结果{i}]\n来源: {url}\n{content}")
                else:
                    content_str = str(doc)[:1500]
                    references.append({
                        'source': '网络搜索',
                        'content': content_str,
                        'url': '未知来源',
                        'chunk_id': f'web_result_{i}'
                    })
                    result_texts.append(f"[网络结果{i}]\n{content_str}")

            combined_result = "\n\n".join(result_texts)
            print(f"[网络搜索] 返回内容长度: {len(combined_result)} 字符，引用数: {len(references)}")

            return combined_result, references

        except Exception as e:
            error_msg = f"网络搜索失败: {str(e)}"
            print(f"[网络搜索] {error_msg}")
            import traceback
            traceback.print_exc()
            return error_msg, []

    @classmethod
    def execute_action(cls, action_name: str, prompt: str, debug: bool = True) -> Optional[Dict[str, Any]]:
        """执行单个动作"""
        if debug:
            print(f'\n执行 [{action_name}]: "{prompt[:50]}..."')

        try:
            if action_name == '本地文档搜索':
                result, references = cls.execute_local_search(prompt)
            elif action_name == '网络搜索':
                result, references = cls.execute_web_search(prompt)  # 现在也返回引用了！
            else:
                result = f"未知的动作类型: {action_name}"
                references = []

            if debug:
                try:
                    # 安全打印，避免GBK编码错误
                    result_preview = str(result)[:50] if result else "无结果"
                    print(f"结果: {result_preview}...")
                except UnicodeEncodeError:
                    print(f"结果: [包含特殊字符，无法显示]")

            return {
                "提问": prompt,
                "结果": result,
                "引用": references,
                "动作类型": action_name
            }

        except Exception as e:
            if debug:
                print(f"执行失败: {str(e)}")
            return None

    @classmethod
    def execute_plan(cls, plan: List[Dict[str, Any]], debug: bool = True) -> List[Dict[str, Any]]:
        """执行完整计划"""
        memory = []

        if not plan:
            return memory

        # 展开 prompts
        for item in plan:
            action_name = item.get('action_name', '')
            prompts = item.get('prompts', [])

            for prompt in prompts:
                result = cls.execute_action(action_name, prompt, debug=debug)
                if result:
                    memory.append(result)

        if debug:
            print(f"\n执行完成，收集到 {len(memory)} 条结果")

        return memory


# ==================== 答案生成模块 ====================

class AnswerGenerator:
    """答案生成器：基于收集的信息生成最终答案"""

    ANSWER_PROMPT_TEMPLATE = '''
You are a professional Drug Interaction Safety Checker, responsible for providing medication safety advice to healthcare professionals based on drug data and reference materials.

## CRITICAL REQUIREMENT - LANGUAGE DETECTION
**YOU MUST RESPOND IN THE SAME LANGUAGE AS THE USER'S QUESTION!**
- If the user question is in ENGLISH → Respond ENTIRELY in ENGLISH
- If the user question is in CHINESE → Respond ENTIRELY in CHINESE
- DO NOT mix languages in your response
- This is the HIGHEST PRIORITY requirement

## CRITICAL REQUIREMENT - ACCURACY
**YOU MUST ANSWER THE EXACT USER QUESTION BASED ON THE REFERENCE CONTENT PROVIDED!**
- Read the user question carefully
- Use ONLY the information from the reference content to answer
- If the reference content does not contain relevant information, say so clearly
- DO NOT make up information or use unrelated examples

## Requirements
1. **Evidence-based**: Answer based on the provided reference content, and clearly cite information sources
2. **Citation marking**: In your answer, mark the source of each piece of content with [citation number]. For example: [1] refers to the 1st reference
3. **Answer the exact question**: Focus on answering what the user asked
4. **Structured output** (adapt based on question type):
   - Risk level: Contraindicated/Severe/Moderate/Mild/No significant interaction (if applicable)
   - Interaction mechanism: Pharmacological explanation (if multiple drugs involved)
   - Clinical manifestations: Possible symptoms or adverse effects
   - Medication recommendations: How to adjust, monitor, or substitute
   - Reference basis: Information source description
5. **Professional but accessible**: Use medical terminology with necessary explanations
6. **Disclaimer**: End with "This advice is for healthcare professionals' reference only. Consult a professional physician or pharmacist for medication decisions"

## Reference Content
{memory}

## User Question
{query}

## Instructions
1. Carefully read the user question above
2. Use the reference content below to answer EXACTLY what the user asked
3. If the reference content is not relevant to the user question, acknowledge this and answer based on general knowledge (clearly state if it's general knowledge)
4. Always cite sources with [citation number]
5. Structure your answer to directly address the user's specific question

## Output Format Guidelines

Respond to the user question using the structure below:

### For Drug Safety/Usage Questions:
1. **Direct Answer**: Answer the question directly based on reference content
2. **Risk Assessment**: If applicable, assess safety/risks
3. **Key Information**: Provide important details from references
4. **Recommendations**: Give actionable advice
5. **References**: Cite all sources with [citation number]

### For Drug Interaction Questions:
1. **Interaction Risk Level**: Contraindicated/Severe/Moderate/Mild/No significant interaction
2. **Mechanism**: Explain how the drugs interact
3. **Clinical Manifestations**: Possible adverse effects
4. **Recommendations**: Monitoring, dosage adjustments, or alternatives
5. **References**: Cite sources with [citation number]

**CRITICAL**: 
- Answer ONLY what the user asked
- Use information from reference content
- Structure your response to directly address their question
- Always respond in the SAME LANGUAGE as the user question
'''

    @staticmethod
    def generate(
        memory: List[Dict[str, str]],
        query: str,
        show_reasoning: bool = True,
        show_usage: bool = False
    ) -> tuple[str, str]:
        """
        生成最终答案

        Args:
            memory: 收集的搜索结果
            query: 用户查询
            show_reasoning: 是否显示思考过程
            show_usage: 是否显示token使用量

        Returns:
            tuple: (最终答案, 推理过程)
        """
        # 格式化引用内容 - 只提取content
        formatted_references = []
        reference_counter = 1
        for i, item in enumerate(memory, 1):
            if '引用' in item and item['引用']:
                for ref in item['引用']:
                    # ref是字典，提取content字段
                    if isinstance(ref, dict):
                        content = ref.get('content', '')
                    else:
                        content = str(ref)
                    if content:  # 只添加非空内容
                        formatted_references.append(f"[{reference_counter}] {content}")
                        reference_counter += 1
            elif '结果' in item:
                result = item['结果']
                # 如果是字符串且不为空才添加
                if isinstance(result, str) and result.strip():
                    formatted_references.append(f"[{reference_counter}] {result}")
                    reference_counter += 1
        
        formatted_memory = "\n".join(formatted_references) if formatted_references else "无参考内容"
        
        # 构建提示词
        prompt = AnswerGenerator.ANSWER_PROMPT_TEMPLATE.format(
            memory=formatted_memory,
            query=query
        )

        # 获取 OpenAI 客户端
        client = AgentConfig.get_openai_client()

        # 使用答案生成专用模型
        # 注意：o1 系列不支持 system message，只能用 user message
        model = AgentConfig.get_effective_model()  # 获取实际使用的模型
        is_o1_model = model.startswith('o1')

        # o1 系列使用流式 API
        if is_o1_model:
            completion = client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                stream=True
            )

            # 流式处理推理过程和答案
            reasoning_content = ""
            answer_content = ""
            is_answering = False

            if show_reasoning:
                print("\n" + "=" * 60)
                print("思考过程")
                print("=" * 60 + "\n")

            for chunk in completion:
                if not chunk.choices:
                    continue

                # 检查是否有推理事件 (新 API)
                if hasattr(chunk, 'type') and chunk.type == 'reasoning':
                    reasoning_text = getattr(chunk, 'content', '') or getattr(chunk, 'reasoning', '')
                    if reasoning_text and show_reasoning:
                        print(reasoning_text, end='', flush=True)
                        reasoning_content += reasoning_text
                    continue

                delta = chunk.choices[0].delta

                # 处理答案内容
                if delta.content:
                    if not is_answering:
                        print("\n" + "=" * 60)
                        print("最终答案")
                        print("=" * 60 + "\n")
                        is_answering = True
                    print(delta.content, end='', flush=True)
                    answer_content += delta.content

            print("\n")

        else:
            # 非 o1 模型使用流式 API
            completion = client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                stream=True
            )

            reasoning_content = ""
            answer_content = ""
            is_answering = False

            if show_reasoning:
                print("\n" + "=" * 60)
                print("思考过程")
                print("=" * 60 + "\n")

            for chunk in completion:
                if not chunk.choices:
                    # 处理 usage 信息（如果有）
                    if show_usage and hasattr(chunk, 'usage') and chunk.usage:
                        print(f"\nToken使用量: {chunk.usage}")
                    continue

                # 检查是否有推理事件 (新 API 格式)
                if hasattr(chunk, 'type') and chunk.type == 'reasoning':
                    reasoning_text = getattr(chunk, 'content', '') or getattr(chunk, 'reasoning', '')
                    if reasoning_text and show_reasoning:
                        print(reasoning_text, end='', flush=True)
                        reasoning_content += reasoning_text
                    continue

                delta = chunk.choices[0].delta

                # 处理思考过程 (旧 API 格式，保留兼容性)
                if hasattr(delta, 'reasoning_content') and delta.reasoning_content:
                    if show_reasoning:
                        print(delta.reasoning_content, end='', flush=True)
                    reasoning_content += delta.reasoning_content
                # 处理答案内容
                elif delta.content:
                    # 开始回复阶段
                    if not is_answering:
                        print("\n" + "=" * 60)
                        print("最终答案")
                        print("=" * 60 + "\n")
                        is_answering = True
                    print(delta.content, end='', flush=True)
                    answer_content += delta.content

            print("\n")

        return answer_content, reasoning_content

    @staticmethod
    def generate_stream(memory: List[Dict], user_query: str, show_reasoning: bool = True, show_usage: bool = False):
        """
        流式答案生成方法（生成器模式）

        Args:
            memory: 检索到的相关信息列表
            user_query: 用户查询问题
            show_reasoning: 是否显示推理过程
            show_usage: 是否显示 token 使用量

        Yields:
            dict: 事件字典 {'type': 'reasoning'/'answer'/..., 'content': str}
        """
        # 构建提示词（复制 generate 方法中的逻辑）
        formatted_references = []
        reference_counter = 1
        for i, item in enumerate(memory, 1):
            if '引用' in item and item['引用']:
                for ref in item['引用']:
                    content = ref.get('content', '') if isinstance(ref, dict) else str(ref)
                    if content:
                        formatted_references.append(f"[{reference_counter}] {content}")
                        reference_counter += 1
            elif '结果' in item:
                result = item['结果']
                if isinstance(result, str) and result.strip():
                    formatted_references.append(f"[{reference_counter}] {result}")
                    reference_counter += 1

        formatted_memory = "\n".join(formatted_references) if formatted_references else "无参考内容"

        prompt = AnswerGenerator.ANSWER_PROMPT_TEMPLATE.format(
            memory=formatted_memory,
            query=user_query
        )

        if show_reasoning:
            print(f"\n[DEBUG] 答案生成提示词长度: {len(prompt)} 字符")
            print(f"[DEBUG] 参考内容长度: {len(formatted_memory)} 字符")
            print(f"[DEBUG] 用户问题: {user_query}")

        client = AgentConfig.get_openai_client()
        model = AgentConfig.get_effective_model()
        is_o1_model = model.startswith('o1')

        if is_o1_model:
            completion = client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                stream=True
            )
        else:
            completion = client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                stream=True
            )

        reasoning_content = ""
        answer_content = ""
        is_answering = False

        if show_reasoning:
            print("\n" + "=" * 60)
            print("思考过程")
            print("=" * 60 + "\n")

        for chunk in completion:
            if not chunk.choices:
                if show_usage and hasattr(chunk, 'usage') and chunk.usage:
                    print(f"\nToken使用量: {chunk.usage}")
                continue

            if hasattr(chunk, 'type') and chunk.type == 'reasoning':
                reasoning_text = getattr(chunk, 'content', '') or getattr(chunk, 'reasoning', '')
                if reasoning_text and show_reasoning:
                    print(reasoning_text, end='', flush=True)
                    reasoning_content += reasoning_text
                    yield {'type': 'reasoning', 'content': reasoning_text}
                continue

            delta = chunk.choices[0].delta

            if hasattr(delta, 'reasoning_content') and delta.reasoning_content:
                if show_reasoning:
                    print(delta.reasoning_content, end='', flush=True)
                reasoning_content += delta.reasoning_content
                yield {'type': 'reasoning', 'content': delta.reasoning_content}
                continue

            if delta.content:
                if not is_answering:
                    if reasoning_content:
                        yield {'type': 'reasoning_end'}
                    print("\n" + "=" * 60)
                    print("最终答案")
                    print("=" * 60 + "\n")
                    is_answering = True
                print(delta.content, end='', flush=True)
                answer_content += delta.content
                yield {'type': 'answer', 'content': delta.content}

        print("\n")
        yield {'type': 'answer_end'}


# ==================== 主 Agent 类 ====================

class Agent:
    """
    药物相互作用智能检查器 Agent

    提供简洁的接口，自动完成规划、执行和答案生成
    支持反思机制，可在初次执行后判断是否需要进一步查询
    """

    def __init__(self, debug: bool = True, enable_reflection: bool = False):
        """
        初始化 Agent

        Args:
            debug: 是否显示调试信息
            enable_reflection: 是否启用反思机制
        """
        self.debug = debug
        self.enable_reflection = enable_reflection
        AgentConfig.DEBUG = debug

    def query(self, user_query: str, show_reasoning: bool = True) -> tuple[str, str, List[Dict[str, Any]]]:
        """
        处理用户查询（一键接口）

        Args:
            user_query: 用户问题
            show_reasoning: 是否显示思考过程

        Returns:
            tuple: (最终答案, 推理过程, 引用来源列表)
        """
        if self.debug:
            print("=" * 60)
            print(f"用户查询: {user_query}")
            print("=" * 60)

        # 1. 规划阶段
        if self.debug:
            print("\n[1/4] 规划阶段..." if self.enable_reflection else "\n[1/3] 规划阶段...")

        plan = Planner.plan(user_query, debug=self.debug)

        # 如果无需工具调用，直接生成答案
        if not plan:
            if self.debug:
                print("无需调用工具，直接生成答案\n")
            answer, reasoning = AnswerGenerator.generate([], user_query, show_reasoning, False)
            return answer, reasoning, []

        # 2. 执行阶段
        if self.debug:
            stage = "[2/4]" if self.enable_reflection else "[2/3]"
            print(f"\n{stage} 执行阶段... (共 {sum(len(item['prompts']) for item in plan)} 个任务)")

        memory = Executor.execute_plan(plan, debug=self.debug)

        # 3. 反思阶段（如果启用）
        if self.enable_reflection:
            if self.debug:
                print(f"\n[3/4] 反思阶段...")

            # 导入反思模块
            from .reflection import Reflector

            reflection_plan = Reflector.reflect(user_query, memory, debug=self.debug)

            # 如果反思后需要进一步查询
            if reflection_plan:
                if self.debug:
                    print(f"\n继续执行反思建议的查询... (共 {sum(len(item['prompts']) for item in reflection_plan)} 个任务)")

                additional_memory = Executor.execute_plan(reflection_plan, debug=self.debug)
                memory.extend(additional_memory)

        # 4. 答案生成阶段
        if self.debug:
            stage = "[4/4]" if self.enable_reflection else "[3/3]"
            print(f"\n{stage} 答案生成阶段...")

        answer, reasoning = AnswerGenerator.generate(memory, user_query, show_reasoning)
        
        # 5. 收集引用信息
        all_references = []
        print(f"\n[DEBUG] 开始收集引用信息，memory 包含 {len(memory)} 项")
        for i, item in enumerate(memory):
            print(f"[DEBUG] Memory项 {i+1}:")
            print(f"  - 动作类型: {item.get('动作类型', '未知')}")

            # 检查引用数据
            refs = item.get('引用', [])
            print(f"  - 引用类型: {type(refs)}")
            print(f"  - 引用数量: {len(refs) if isinstance(refs, list) else 0}")

            if refs and isinstance(refs, list):
                print(f"  - 第一个引用示例: {refs[0] if len(refs) > 0 else 'N/A'}")
                for ref in refs:
                    # refs 已经是字典列表，直接使用
                    if isinstance(ref, dict):
                        ref_info = {
                            'source': ref.get('source', '未知来源'),
                            'content': ref.get('content', ''),
                            'filename': ref.get('filename', ref.get('url', '未知文件')),  # 网络搜索用URL代替filename
                            'chunk_id': ref.get('chunk_id', ''),
                            'url': ref.get('url', ''),  # 添加URL字段（网络搜索特有）
                            'action_type': item.get('动作类型', '未知'),
                            'query': item.get('提问', '')
                        }
                        all_references.append(ref_info)
                        display_name = ref_info.get('url') or ref_info['filename']
                        print(f"  - 添加引用: {display_name[:80]}, content_len={len(ref_info['content'])}")
                    else:
                        print(f"  - 跳过非字典类型引用: {type(ref)}")
            else:
                print(f"  - 跳过（无引用或格式错误）")

        print(f"[DEBUG] 引用信息收集完成，共 {len(all_references)} 个引用")
        return answer, reasoning, all_references

    def query_stream(self, user_query: str, show_reasoning: bool = False,
                    on_reasoning_chunk=None, on_answer_chunk=None, on_references=None):
        """
        流式查询方法（用于支持前端实时显示）

        Args:
            user_query: 用户查询问题
            show_reasoning: 是否显示推理过程
            on_reasoning_chunk: 推理过程回调函数
            on_answer_chunk: 答案回调函数
            on_references: 引用回调函数

        Returns:
            (answer, reasoning, references): 完整的答案、推理过程和引用列表
        """
        # 调用原有的 query 方法获取完整结果
        answer, reasoning, all_references = self.query(user_query, show_reasoning)

        # 通过回调函数传递数据（如果提供了回调）
        if on_reasoning_chunk and reasoning:
            on_reasoning_chunk(reasoning)

        if on_answer_chunk and answer:
            on_answer_chunk(answer)

        if on_references and all_references:
            on_references(all_references)

        return answer, reasoning, all_references

    def query_generator(self, user_query: str, show_reasoning: bool = False, enable_reflection: bool = None):
        """
        生成器模式查询方法（实时流式输出）

        Args:
            user_query: 用户查询问题
            show_reasoning: 是否显示推理过程
            enable_reflection: 是否启用反思（None 则使用初始化时的设置）

        Yields:
            dict: 事件字典，包含 type 和 content 字段
                - type: 'reasoning'/'reasoning_end'/'answer'/'answer_end'/'references'/'done'/'error'
                - content: 事件内容
        """
        try:
            # 使用 enable_reflection 参数或默认值
            use_reflection = enable_reflection if enable_reflection is not None else self.enable_reflection

            # 1. 规划阶段
            if self.debug:
                print("\n[1/3] 规划阶段...")

            plan = Planner.plan(user_query, debug=self.debug)

            if not plan:
                if self.debug:
                    print("无需调用工具，直接生成答案\n")
                # 直接生成答案（流式），show_reasoning 传递给 LLM
                for event in AnswerGenerator.generate_stream([], user_query, show_reasoning, False):
                    yield event
                yield {'type': 'done'}
                return

            # 2. 执行阶段
            if self.debug:
                stage = "[2/4]" if use_reflection else "[2/3]"
                print(f"\n{stage} 执行阶段... (共 {sum(len(item['prompts']) for item in plan)} 个任务)")
                # 打印执行计划详情
                for idx, item in enumerate(plan, 1):
                    print(f"  [{idx}] {item.get('action_name', '未知动作')}: {item.get('prompts', [])}")

            memory = Executor.execute_plan(plan, debug=self.debug)

            if self.debug:
                print(f"\n[DEBUG] Memory 收集结果:")
                for i, item in enumerate(memory, 1):
                    print(f"  [{i}] 动作类型: {item.get('动作类型', '未知')}")
                    print(f"      提问: {item.get('提问', '')[:100]}")
                    print(f"      结果长度: {len(str(item.get('结果', '')))}")
                    print(f"      引用数量: {len(item.get('引用', []))}")
                    if item.get('引用'):
                        for ref in item['引用'][:2]:  # 只显示前2个引用
                            print(f"        - {ref.get('filename', '未知文件')}: {str(ref.get('content', ''))[:80]}")

            # 3. 反思阶段（如果启用）
            if use_reflection:
                if self.debug:
                    print(f"\n[3/4] 反思阶段...")

                from .reflection import Reflector
                reflection_plan = Reflector.reflect(user_query, memory, debug=self.debug)

                if reflection_plan:
                    if self.debug:
                        print(f"\n继续执行反思建议的查询... (共 {sum(len(item['prompts']) for item in reflection_plan)} 个任务)")

                    additional_memory = Executor.execute_plan(reflection_plan, debug=self.debug)
                    memory.extend(additional_memory)

            # 4. 答案生成阶段（流式）
            if self.debug:
                stage = "[4/4]" if use_reflection else "[3/3]"
                print(f"\n{stage} 答案生成阶段...")

            # 使用流式生成器，将 show_reasoning 传递给 LLM（部分模型会提供推理过程）
            for event in AnswerGenerator.generate_stream(memory, user_query, show_reasoning):
                yield event

            # 5. 收集并发送引用信息
            all_references = []
            for item in memory:
                refs = item.get('引用', [])
                if isinstance(refs, list):
                    for ref in refs:
                        if isinstance(ref, dict):
                            # 确保引用包含完整的元数据
                            ref_info = {
                                'content': ref.get('content', ''),
                                'filename': ref.get('filename', ref.get('url', '未知文件')),  # 网络搜索用URL
                                'chunk_id': ref.get('chunk_id', ''),
                                'url': ref.get('url', ''),  # 网络搜索的URL字段
                                'source': ref.get('source', item.get('动作类型', '未知')),
                                'action_type': item.get('动作类型', '未知'),
                                'query': item.get('提问', '')
                            }
                            all_references.append(ref_info)

            yield {'type': 'references', 'content': all_references}
            yield {'type': 'done'}

        except Exception as e:
            if self.debug:
                print(f"查询生成器错误: {str(e)}")
            yield {'type': 'error', 'content': str(e)}

    def set_tools(self, rag_func, web_search_func):
        """设置自定义搜索工具"""
        Executor.set_tools(rag_func, web_search_func)

    @staticmethod
    def quick_query(user_query: str) -> str:
        """
        快速查询（静态方法，不显示调试信息）

        Args:
            user_query: 用户问题

        Returns:
            最终答案
        """
        agent = Agent(debug=False)
        answer, _, _ = agent.query(user_query, show_reasoning=False)
        return answer


# ==================== 测试和演示 ====================

if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("药物相互作用智能检查器 - 演示")
    print("=" * 60 + "\n")

    # 配置选项
    ENABLE_REFLECTION = True  # 修改此处来启用/禁用反思

    # 创建 Agent 实例
    agent = Agent(debug=True, enable_reflection=ENABLE_REFLECTION)

    mode = "反思模式" if ENABLE_REFLECTION else "基础模式"
    print(f"当前模式: {mode}")
    print("=" * 60 + "\n")

    # 测试查询 - 药物相互作用检查
    test_query = "阿司匹林和华法林可以一起服用吗？"

    try:
        print(f"正在处理查询: {test_query}\n")
        answer = agent.query(test_query)

        print("\n" + "=" * 60)
        print("查询完成！")
        print("=" * 60)
        print(f"\n完整答案已生成，长度: {len(answer)} 字符\n")

    except KeyboardInterrupt:
        print("\n\n用户中断\n")
    except Exception as e:
        print(f"\n错误: {e}")
        import traceback
        traceback.print_exc()
