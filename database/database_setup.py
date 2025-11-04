from huggingface_hub import snapshot_download
from milvus_model.hybrid import BGEM3EmbeddingFunction
from pymilvus import (
    connections,
    utility,
    FieldSchema,
    CollectionSchema,
    DataType,
    Collection,
)


def download_bge_model(model_path=None):
    """
    下载BGE-M3模型
    
    Args:
        model_path (str): 模型保存路径，默认为项目根目录下的"./models/bge-m3"
    """
    if model_path is None:
        # 获取项目根目录
        import os
        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        model_path = os.path.join(project_root, "models", "bge-m3")
    
    # 确保目录存在
    import os
    os.makedirs(model_path, exist_ok=True)
    
    snapshot_download("BAAI/bge-m3", local_dir=model_path, local_dir_use_symlinks=False)
    print(f"BGE-M3模型已下载到: {model_path}")
    return model_path


def create_embedding_function(model_path=None, use_fp16=False, device="cpu"):
    """
    创建BGE-M3嵌入函数
    
    Args:
        model_path (str): 模型路径，默认为项目根目录下的"./models/bge-m3"
        use_fp16 (bool): 是否使用半精度，默认为False
        device (str): 设备类型，默认为"cpu"
        
    Returns:
        BGEM3EmbeddingFunction: 嵌入函数对象
    """
    if model_path is None:
        # 获取项目根目录
        import os
        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        model_path = os.path.join(project_root, "models", "bge-m3")
    
    ef = BGEM3EmbeddingFunction(model_name_or_path=model_path, use_fp16=use_fp16, device=device)
    print(f"嵌入函数创建成功，密集向量维度: {ef.dim['dense']}")
    return ef


def generate_embeddings(embedding_function, chunks):
    """
    为文本块生成嵌入向量
    
    Args:
        embedding_function: BGE-M3嵌入函数
        chunks (list): 文本块列表
        
    Returns:
        dict: 包含稀疏和密集向量的字典
    """
    chunks_embeddings = embedding_function(chunks)
    print(f"为 {len(chunks)} 个文本块生成了嵌入向量")
    return chunks_embeddings


def setup_milvus_collection(
    collection_name="hybrid_demo",
    host="localhost",
    port="19530",
    dense_dim=None,
    drop_existing=True,
):
    """
    设置Milvus集合和索引
    
    Args:
        collection_name (str): 集合名称，默认为"hybrid_demo"
        host (str): Milvus服务器地址，默认为"localhost"
        port (str): Milvus服务器端口，默认为"19530"
        dense_dim (int): 密集向量维度
        
    Returns:
        Collection: Milvus集合对象
    """
    # 连接Docker中的Milvus数据库
    connections.connect("default", host=host, port=port)
    print(f"已连接到Milvus数据库: {host}:{port}")
    
    # 定义字段
    fields = [
        FieldSchema(
            name="pk", dtype=DataType.VARCHAR, is_primary=True, auto_id=True, max_length=100
        ),
        FieldSchema(name="text", dtype=DataType.VARCHAR, max_length=2048),
        FieldSchema(name="filename", dtype=DataType.VARCHAR, max_length=255),
        FieldSchema(name="chunk_id", dtype=DataType.VARCHAR, max_length=100),
        FieldSchema(name="sparse_vector", dtype=DataType.SPARSE_FLOAT_VECTOR),
        FieldSchema(name="dense_vector", dtype=DataType.FLOAT_VECTOR, dim=dense_dim),
    ]
    schema = CollectionSchema(fields)
    
    # 创建或重建集合
    if utility.has_collection(collection_name):
        if drop_existing:
            Collection(collection_name).drop()
            print(f"已删除现有集合: {collection_name}")
        else:
            col = Collection(collection_name)
            col.load()
            print(f"使用已存在的集合: {collection_name}")
            return col
    
    col = Collection(collection_name, schema, consistency_level="Strong")
    print(f"已创建新集合: {collection_name}")
    
    # 创建索引
    sparse_index = {"index_type": "SPARSE_INVERTED_INDEX", "metric_type": "IP"}
    col.create_index("sparse_vector", sparse_index)
    
    dense_index = {"index_type": "AUTOINDEX", "metric_type": "IP"}
    col.create_index("dense_vector", dense_index)
    
    col.load()
    print("索引创建完成，集合已加载")
    
    return col


def truncate_text_chunks(chunks, max_length=2048):
    """
    截断文本块以确保不超过数据库字段的最大长度
    
    Args:
        chunks (list): 文本块列表
        max_length (int): 最大长度限制，默认为2048
        
    Returns:
        list: 截断后的文本块列表
    """
    truncated_chunks = []
    for i, chunk in enumerate(chunks):
        if len(chunk) > max_length:
            truncated_chunk = chunk[:max_length-3] + "..."
            print(f"警告: 文本块 {i+1} 长度 {len(chunk)} 超过限制，已截断为 {len(truncated_chunk)} 字符")
            truncated_chunks.append(truncated_chunk)
        else:
            truncated_chunks.append(chunk)
    return truncated_chunks


def insert_data_to_milvus(collection, chunks, chunks_embeddings, filenames, chunk_ids, batch_size=50):
    """
    将数据批量插入Milvus数据库
    
    Args:
        collection: Milvus集合对象
        chunks (list): 文本块列表
        chunks_embeddings (dict): 嵌入向量字典
        filenames (list): 文件名列表
        chunk_ids (list): 块ID列表
        batch_size (int): 批处理大小，默认为50
        
    Returns:
        int: 插入的实体数量
    """
    # 截断过长的文本块
    chunks = truncate_text_chunks(chunks, max_length=2048)
    
    print(f"准备插入 {len(chunks)} 个文本块")
    print(f"稀疏向量数量: {chunks_embeddings['sparse'].shape[0] if hasattr(chunks_embeddings['sparse'], 'shape') else len(chunks_embeddings['sparse'])}")
    print(f"密集向量数量: {len(chunks_embeddings['dense'])}")
    
    for i in range(0, len(chunks), batch_size):
        batch_chunks = chunks[i : i + batch_size]
        batch_sparse = chunks_embeddings["sparse"][i : i + batch_size]
        batch_dense = chunks_embeddings["dense"][i : i + batch_size]
        
        print(f"插入批次 {i//batch_size + 1}: {len(batch_chunks)} 个文本块")
        
        batch_filenames = filenames[i : i + batch_size]
        batch_chunk_ids = chunk_ids[i : i + batch_size]
        
        batched_entities = [
            batch_chunks,
            batch_filenames,
            batch_chunk_ids,
            batch_sparse,
            batch_dense,
        ]
        
        try:
            result = collection.insert(batched_entities)
            print(f"批次插入成功，返回结果: {result}")
        except Exception as e:
            print(f"批次插入失败: {e}")
            raise
    
    # 刷新集合以确保数据被持久化
    collection.flush()
    print(f"数据插入完成，总实体数量: {collection.num_entities}")
    return collection.num_entities


def setup_database_pipeline(chunks, model_path=None, collection_name="hybrid_demo", host="localhost", port="19530"):
    """
    完整的数据库设置流程
    
    Args:
        chunks (list): 文本块列表
        model_path (str): 模型保存路径，默认为项目根目录下的"./models/bge-m3"
        collection_name (str): 集合名称
        host (str): Milvus服务器地址，默认为"localhost"
        port (str): Milvus服务器端口，默认为"19530"
        
    Returns:
        tuple: (collection, embedding_function) 集合对象和嵌入函数
    """
    # 1. 下载模型
    actual_model_path = download_bge_model(model_path)
    
    # 2. 创建嵌入函数
    ef = create_embedding_function(actual_model_path)
    
    # 3. 生成嵌入向量
    chunks_embeddings = generate_embeddings(ef, chunks)
    
    # 4. 设置Milvus集合
    col = setup_milvus_collection(collection_name, host, port, ef.dim["dense"])
    
    # 5. 插入数据
    insert_data_to_milvus(col, chunks, chunks_embeddings)
    
    return col, ef


if __name__ == "__main__":
    # 示例用法
    import sys
    import os
    sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    
    from chunking.chunking import chunk_documents
    from parsing.docparsing import parse_documents
    
    # 解析和切分文档
    documents = parse_documents()
    chunks = chunk_documents(documents, max_chunk_size=300)
    
    # 设置数据库
    collection, embedding_function = setup_database_pipeline(chunks)
    
    print("数据库设置完成！")
