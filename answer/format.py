"""
答案格式化模块
提供文本格式化、提示词生成和LLM调用功能
"""

from openai import OpenAI
from pprint import pprint


def format_list_with_markers(input_list):
    """
    格式化列表，为每个项目添加编号标记

    Args:
        input_list: 要格式化的列表，可以是字符串列表或字典列表

    Returns:
        str: 格式化后的字符串
    """
    if not input_list:
        return "无参考内容"

    result = ""
    for index, item in enumerate(input_list, 1):
        # 如果是字典，取content字段
        if isinstance(item, dict):
            content = item.get('content', str(item))
        else:
            content = str(item)

        # 安全处理特殊字符，避免GBK编码错误
        try:
            # 尝试编码为GBK（Windows终端默认编码）
            content.encode('gbk', errors='replace')
        except (UnicodeEncodeError, AttributeError):
            # 如果失败，替换无法编码的字符
            content = content.encode('utf-8', errors='ignore').decode('utf-8', errors='ignore')

        result += f"[{index}] {content}\n"

    return result


def create_rag_prompt(references, query):
    """
    创建RAG提示词
    
    Args:
        references: 参考内容列表（字符串列表或字典列表）
        query: 用户问题
        
    Returns:
        str: 格式化的提示词
    """
    # 如果references是字典列表，提取content字段
    if references and isinstance(references[0], dict):
        reference_texts = [ref.get('content', str(ref)) for ref in references]
    else:
        reference_texts = references
    
    formatted_references = format_list_with_markers(reference_texts)
    
    prompt = f"""
你是一个智能助手，负责根据用户的问题和提供的参考内容生成回答。请严格按照以下要求生成回答：
1. 回答必须基于提供的参考内容。
2. 在回答中，每一块内容都必须标注引用的来源，格式为：[引用编号]。例如：[1] 表示引用自第1条参考内容。
3. 如果没有参考内容，请明确说明。如果没有参考知识，根据你自己的知识进行回答

参考内容：
{formatted_references}

用户问题：{query}
"""
    return prompt


def call_openai_api(prompt, api_key=None, model="gpt-4o"):
    """
    调用OpenAI API生成回答
    
    Args:
        prompt: 提示词
        api_key: OpenAI API密钥，如果为None则从config.py获取
        model: 使用的模型，默认为gpt-4o
        
    Returns:
        str: AI生成的回答
    """
    import os
    
    # 如果没有提供API密钥，尝试从config.py获取
    if not api_key:
        try:
            import sys
            import os
            # 添加当前目录到路径
            current_dir = os.path.dirname(os.path.abspath(__file__))
            if current_dir not in sys.path:
                sys.path.append(current_dir)
            from config import OPENAI_API_KEY
            api_key = OPENAI_API_KEY
        except ImportError:
            # 如果无法导入config，尝试从环境变量获取
            api_key = os.getenv('OPENAI_API_KEY')
    
    if not api_key:
        return "错误：未提供API密钥。请在config.py中设置OPENAI_API_KEY或设置环境变量"
    
    try:
        client = OpenAI(api_key=api_key)
        completion = client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )
        return completion.choices[0].message.content
    except Exception as e:
        return f"API调用失败: {e}"


def generate_answer_with_references(references, query, api_key=None, model="gpt-4o", show_prompt=False):
    """
    基于参考内容生成回答的完整流程
    
    Args:
        references: 参考内容列表
        query: 用户问题
        api_key: OpenAI API密钥
        model: 使用的模型，默认为gpt-4o
        show_prompt: 是否显示提示词，默认为False
        
    Returns:
        str: AI生成的回答
    """
    # 创建提示词
    prompt = create_rag_prompt(references, query)
    
    # 显示提示词（可选）
    if show_prompt:
        print("=== 提示词 ===")
        print(prompt)
        print("=" * 50)
    
    # 调用API生成回答
    answer = call_openai_api(prompt, api_key, model)
    
    return answer


def demo_usage():
    """
    演示用法
    """
    # 示例参考内容
    sample_references = [
        "ES9内饰秉承'以人为本'的设计理念，打造宁静、舒适、科技感十足的乘坐空间。",
        "ES9配备先进的智能座舱系统，以用户为中心打造沉浸式交互体验。",
        "55英寸超宽曲面OLED液晶仪表盘与中控屏，分辨率7680×1080像素。"
    ]
    
    # 示例问题
    sample_query = "什么是以人为本的座舱？"
    
    # 显示格式化的参考内容
    print("=== 格式化的参考内容 ===")
    formatted_refs = format_list_with_markers(sample_references)
    print(formatted_refs)
    
    # 生成提示词
    print("=== 生成的提示词 ===")
    prompt = create_rag_prompt(sample_references, sample_query)
    print(prompt)
    
    # 生成回答
    print("=== 生成的回答 ===")
    answer = generate_answer_with_references(sample_references, sample_query, show_prompt=True)
    print(answer)

if __name__ == "__main__":
    demo_usage()