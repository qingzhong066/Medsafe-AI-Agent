"""
RAG流程模块 - 简化版本
直接调用之前写好的函数
"""

import sys
import os

# 添加路径以导入其他模块
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.append(parent_dir)

# 导入之前写好的函数
from hybridsearch.hybridsearch import hybrid_search, connect_to_milvus
from database.database_setup import create_embedding_function
from answer.format import format_list_with_markers

# 全局变量
col = None
ef = None

def init_rag_system():
    """初始化RAG系统"""
    global col, ef
    if col is None:
        col = connect_to_milvus()
    if ef is None:
        ef = create_embedding_function()

def retrieval(query, sparse_weight=0.7, dense_weight=1.0, limit=20):
    """
    检索相关文档

    Args:
        query: 查询文本
        sparse_weight: 稀疏向量权重
        dense_weight: 密集向量权重
        limit: 返回结果数量限制（默认20以提高召回率）

    Returns:
        list: 检索到的相关文档列表
    """
    init_rag_system()

    query_embeddings = ef([query])
    hybrid_results = hybrid_search(
        col,
        query_embeddings["dense"][0],
        query_embeddings["sparse"]._getrow(0),
        sparse_weight=sparse_weight,
        dense_weight=dense_weight,
        limit=limit
    )
    return hybrid_results

def rag(query, show_references=False, limit=20):
    """
    完整的RAG流程（仅检索，不生成答案）

    Args:
        query: 用户问题
        show_references: 是否显示参考内容
        limit: 检索文档数量限制

    Returns:
        tuple: (格式化的引用文本, 空字符串（兼容性），原始引用列表)
    """
    # 直接调用之前写好的函数
    references = retrieval(query, limit=limit)

    # 格式化为带标记的文本（原始notebook的逻辑）
    formatted_references = format_list_with_markers(references)

    # 不再在RAG层生成答案，答案生成由Agent层统一处理
    # 保留返回值结构以兼容现有代码
    answer = ""  # 空字符串，表示不在此处生成答案

    if show_references:
        print(f"[RAG] 检索到 {len(references)} 条相关文档（limit={limit}）")

    # 返回格式化的引用文本、空答案和原始引用列表
    return formatted_references, answer, references

if __name__ == "__main__":
    reference, result = rag('介绍一下阿司匹林的药理作用', show_references=True)
    print("=== 生成的回答 ===")
    print(result)