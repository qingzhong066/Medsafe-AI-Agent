"""
网络搜索流程模块
提供基于网络搜索的问答功能
"""

import sys
import os
from time import time

# 添加路径以导入其他模块
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.append(parent_dir)

# 导入必要的模块
from websearch.src.retrieval import web_retrieval
from answer.format import call_openai_api


def create_web_search_prompt(web_results, query):
    """
    创建网络搜索提示词
    
    Args:
        web_results: 网络搜索结果
        query: 用户查询
        
    Returns:
        str: 格式化的提示词
    """
    prompt = f"""
Web 搜索结果：
{web_results}

指令：你是一个/一名销售助手。使用提供的网络搜索结果，对给定的查询写一个全面而详细的回复。
确保在引用后使用 [number] 标记引用。
在回答的最后，列出带索引的相应参考文献，每个参考文献包含网络搜索结果中的网址和引用句子，按照您在上面标记的顺序排列，这些句子应该与网络搜索结果中的完全相同。
以下是参考文献的示例：
    [1] 网址：https://www.pocketgamer.biz/news/81670/tencent-and-netease-dominated-among-chinas-top-developers-in-q1/
        引用句子：腾讯在本季度占据了国内市场收入的大约50%，相比之下2022年第一季度为40%。

查询：{query}

请你过滤掉检索结果中的不相关性的部分进行回答，如果没有相关的部分，按照你自己的知识进行回答
"""
    return prompt


def web_search_answer(query, api_key=None, model="gpt-4o", show_results=False, measure_time=False):
    """
    基于网络搜索生成回答
    
    Args:
        query: 用户查询
        api_key: OpenAI API密钥
        model: 使用的模型
        show_results: 是否显示搜索结果
        measure_time: 是否测量搜索时间
        
    Returns:
        str: AI生成的回答
    """
    try:
        # 测量搜索时间
        if measure_time:
            start_time = time()
        
        # 执行网络搜索
        web_results = web_retrieval(query)
        
        if measure_time:
            search_time = time() - start_time
            print(f"网络搜索耗时: {search_time:.2f}秒")
        
        # 检查搜索结果是否为空
        if not web_results:
            return "抱歉，没有找到相关的网络搜索结果。请检查网络连接或尝试其他查询。"
        
        # 显示搜索结果（可选）
        if show_results:
            print("=== 网络搜索结果 ===")
            print(f"找到 {len(web_results)} 条结果")
            for i, result in enumerate(web_results[:3], 1):  # 只显示前3条
                print(f"[{i}] {str(result)[:200]}...")
            print("=" * 50)
        
        # 将Document对象转换为字符串列表
        if web_results and hasattr(web_results[0], 'page_content'):
            # web_results是Document对象的列表
            web_results_text = [doc.page_content for doc in web_results if hasattr(doc, 'page_content')]
        else:
            # web_results可能已经是字符串列表
            web_results_text = [str(r) for r in web_results] if web_results else []
        
        # 创建提示词
        prompt = create_web_search_prompt(web_results_text, query)
        
        # 调用API生成回答
        answer = call_openai_api(prompt, api_key, model)
        
        return answer
        
    except Exception as e:
        error_msg = f"网络搜索失败: {e}"
        print(f"错误详情: {error_msg}")
        return f"{error_msg}\n\n可能的原因：\n1. 网络连接问题\n2. Serper API密钥未配置\n3. 搜索服务暂时不可用\n\n建议：请检查网络连接或配置API密钥后重试。"


def web_search_with_timing(query, api_key=None, model="gpt-4o"):
    """
    带时间测量的网络搜索（兼容原有接口）
    
    Args:
        query: 用户查询
        api_key: OpenAI API密钥
        model: 使用的模型
        
    Returns:
        str: AI生成的回答
    """
    return web_search_answer(query, api_key, model, measure_time=True)


def check_web_search_config():
    """
    检查网络搜索配置
    """
    print("=== 网络搜索配置检查 ===")
    
    try:
        # 检查配置文件
        config_path = os.path.join(current_dir, "websearch", "src", "config", "config.yaml")
        if os.path.exists(config_path):
            import yaml
            with open(config_path, 'r', encoding='utf-8') as file:
                config = yaml.safe_load(file)
            
            serper_key = config.get("serper_api_key", "")
            if serper_key:
                print("✅ Serper API密钥已配置")
            else:
                print("❌ Serper API密钥未配置")
                print("   请在 websearch/src/config/config.yaml 中设置 serper_api_key")
        else:
            print("❌ 配置文件不存在")
            
    except Exception as e:
        print(f"❌ 配置检查失败: {e}")
    
    print("=" * 50)


def demo_web_search():
    """
    演示网络搜索功能
    """
    # 先检查配置
    check_web_search_config()
    
    test_queries = [
        "小米汽车SU7的配置",
        "小米SU7的发动机",
        "特斯拉Model Y最新价格"
    ]
    
    for query in test_queries:
        print(f"\n=== 查询: {query} ===")
        answer = web_search_answer(query, show_results=True, measure_time=True)
        print(f"回答: {answer[:200]}...")


if __name__ == "__main__":
    # 兼容原有调用方式
    query = "小米SU7的发动机"
    print("=== 网络搜索回答 ===")
    answer = web_search_answer(query, show_results=True, measure_time=True)
    print(answer)