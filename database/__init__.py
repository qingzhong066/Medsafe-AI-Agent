"""
Database模块 - 数据库设置和数据摄取
"""

from .database_setup import (
    download_bge_model,
    create_embedding_function,
    generate_embeddings,
    setup_milvus_collection,
    insert_data_to_milvus,
    setup_database_pipeline
)
from .ingest import (
    chunk_text,
    preprocess_documents,
    ingest_documents
)

__all__ = [
    'download_bge_model',
    'create_embedding_function',
    'generate_embeddings',
    'setup_milvus_collection',
    'insert_data_to_milvus',
    'setup_database_pipeline',
    'chunk_text',
    'preprocess_documents',
    'ingest_documents'
]
