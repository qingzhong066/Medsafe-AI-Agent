"""
Utility functions for ingesting user-provided documents into Milvus.
"""

from __future__ import annotations

from typing import Iterable, List, Sequence, Tuple, Dict, Any

from database.database_setup import (
    create_embedding_function,
    setup_milvus_collection,
    insert_data_to_milvus,
)

_EMBEDDING_FUNCTION = None


def _get_embedding_function():
    global _EMBEDDING_FUNCTION
    if _EMBEDDING_FUNCTION is None:
        _EMBEDDING_FUNCTION = create_embedding_function()
    return _EMBEDDING_FUNCTION


def chunk_text(text: str, chunk_size: int = 800) -> List[str]:
    """
    Split raw text into roughly `chunk_size`-character blocks while preserving line breaks.
    """
    lines = text.splitlines()
    chunks: List[str] = []
    current: List[str] = []
    current_len = 0

    for line in lines:
        line_len = len(line)
        if current and current_len + line_len > chunk_size:
            chunks.append("\n".join(current).strip())
            current = []
            current_len = 0
        current.append(line)
        current_len += line_len

    if current:
        chunks.append("\n".join(current).strip())

    return [chunk for chunk in chunks if chunk]


def preprocess_documents(
    documents: Sequence[Tuple[str, str]], chunk_size: int = 800
) -> Tuple[List[str], List[Dict[str, Any]], List[str], List[str]]:
    """
    Prepare flattened chunk list along with per-document statistics.
    """
    flattened: List[str] = []
    filenames: List[str] = []
    chunk_ids: List[str] = []
    stats: List[Dict[str, Any]] = []

    for name, content in documents:
        clean_content = (content or "").strip()
        if not clean_content:
            continue
        doc_chunks = chunk_text(clean_content, chunk_size=chunk_size)
        
        # 为每个chunk添加文件名和chunk_id
        for i, chunk in enumerate(doc_chunks):
            flattened.append(chunk)
            filenames.append(name)
            chunk_ids.append(f"{name}_chunk_{i+1}")
        
        stats.append({"filename": name, "chunks": len(doc_chunks)})

    return flattened, stats, filenames, chunk_ids


def ingest_documents(
    documents: Sequence[Tuple[str, str]],
    *,
    collection_name: str = "medicine_docs",
    host: str = "localhost",
    port: str = "19530",
    chunk_size: int = 800,
    reset: bool = False,
) -> Dict[str, Any]:
    """
    Ingest user-supplied documents into Milvus.
    """
    if not documents:
        raise ValueError("No documents provided for ingestion.")

    chunks, stats, filenames, chunk_ids = preprocess_documents(documents, chunk_size=chunk_size)
    if not chunks:
        raise ValueError("Provided documents are empty after preprocessing.")

    # --- 调试输出，看看每个 chunk ---
    for idx, chunk in enumerate(chunks, 1):
        print(f"[DEBUG] chunk #{idx} ({len(chunk)} chars) from {filenames[idx-1]}")
        print(chunk[:500])  # 太长可以只看前 500 个字符
        print("-" * 40)
    # --- 调试输出结束 ---
    embedding_function = _get_embedding_function()
    embeddings = embedding_function(chunks)

    collection = setup_milvus_collection(
        collection_name=collection_name,
        host=host,
        port=port,
        dense_dim=embedding_function.dim["dense"],
        drop_existing=reset,
    )

    initial_entities = collection.num_entities
    total_entities = insert_data_to_milvus(collection, chunks, embeddings, filenames, chunk_ids)

    return {
        "collection": collection_name,
        "documents": len(stats),
        "document_details": stats,
        "total_chunks": len(chunks),
        "reset": reset,
        "entities_before": initial_entities,
        "entities_after": total_entities,
        "entities_added": total_entities - initial_entities,
    }
    
