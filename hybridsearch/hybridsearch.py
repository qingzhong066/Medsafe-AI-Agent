"""
Hybrid search helpers built on top of Milvus.

The module exposes three entry points:
    - dense_search:    pure dense vector retrieval
    - sparse_search:   pure sparse vector retrieval
    - hybrid_search:   weighted dense + sparse retrieval with retries
"""

from __future__ import annotations

import time
from typing import Any, Iterable, List, Optional

from pymilvus import (
    connections,
    Collection,
    AnnSearchRequest,
    WeightedRanker,
    MilvusException,
)

try:
    from pymilvus import utility
except ImportError:  # pragma: no cover - older PyMilvus versions
    utility = None  # type: ignore[assignment]

try:
    from agent.config_loader import get as get_config
except Exception:
    get_config = None  # type: ignore[assignment]


def _wait_for_collection_ready(
    collection_name: str, timeout: float = 30.0, interval: float = 0.5
) -> bool:
    """
    Wait until the requested collection is fully loaded.

    Milvus may accept the load() call but still be warming up segments. Without
    waiting, early queries can hit "Timestamp lag too large". When utility APIs
    are not available we treat the collection as ready.
    """
    if utility is None:
        return True

    deadline = time.time() + timeout
    last_progress: Optional[Any] = None

    while time.time() < deadline:
        try:
            state = utility.load_state(collection_name)
        except Exception:
            # The current PyMilvus version does not expose load_state; stop waiting.
            return True

        if "loaded" in str(state).lower():
            return True

        try:
            progress = utility.get_loading_progress(collection_name)
        except Exception:
            progress = None

        if progress and progress != last_progress:
            print(f"[Milvus] Waiting for collection '{collection_name}' to finish loading: {progress}")
            last_progress = progress

        time.sleep(interval)

    print(f"[WARN] Collection '{collection_name}' did not finish loading in {timeout}s; continuing anyway.")
    return False


def dense_search(col: Collection, query_dense_embedding: Iterable[float], limit: int = 10) -> List[str]:
    """Run a dense-only search against the Milvus collection."""
    try:
        search_params = {"metric_type": "IP", "params": {}}
        results = col.search(
            [query_dense_embedding],
            anns_field="dense_vector",
            limit=limit,
            output_fields=["text"],
            param=search_params,
            guarantee_timestamp=1,
        )[0]
        return [hit.get("text") for hit in results]
    except Exception as exc:  # noqa: BLE001 - log and recover
        print(f"密集向量搜索失败: {exc}")
        return []


def sparse_search(col: Collection, query_sparse_embedding: Any, limit: int = 10) -> List[str]:
    """Run a sparse-only search against the Milvus collection."""
    try:
        search_params = {"metric_type": "IP", "params": {}}
        results = col.search(
            [query_sparse_embedding],
            anns_field="sparse_vector",
            limit=limit,
            output_fields=["text"],
            param=search_params,
            guarantee_timestamp=1,
        )[0]
        return [hit.get("text") for hit in results]
    except Exception as exc:  # noqa: BLE001 - log and recover
        print(f"稀疏向量搜索失败: {exc}")
        return []


def hybrid_search(
    col: Collection,
    query_dense_embedding: Iterable[float],
    query_sparse_embedding: Any,
    sparse_weight: float = 1.0,
    dense_weight: float = 1.0,
    limit: int = 10,
    max_retries: int = 3,
    retry_delay: float = 0.5,
) -> List[dict]:
    """
    Run a weighted dense+sparse search with retry protection for Milvus timestamp lag.

    Returns a list of reference dictionaries with text, filename, and chunk_id.
    When Milvus reports a timestamp lag we back off and retry a few times before giving up.
    """
    last_error: Optional[Exception] = None

    dense_search_params = {"metric_type": "IP", "params": {}}
    sparse_search_params = {"metric_type": "IP", "params": {}}

    dense_request = AnnSearchRequest(
        [query_dense_embedding], "dense_vector", dense_search_params, limit=limit
    )
    sparse_request = AnnSearchRequest(
        [query_sparse_embedding], "sparse_vector", sparse_search_params, limit=limit
    )
    reranker = WeightedRanker(sparse_weight, dense_weight)

    for attempt in range(1, max_retries + 1):
        try:
            results = col.hybrid_search(
                [sparse_request, dense_request],
                rerank=reranker,
                limit=limit,
                output_fields=["text", "filename", "chunk_id"],
                guarantee_timestamp=1,
            )[0]
            # 返回完整的引用对象
            references = []
            for hit in results:
                ref = {
                    "content": hit.get("text") or "",
                    "filename": hit.get("filename") or "未知文件",
                    "chunk_id": hit.get("chunk_id") or "",
                    "source": "本地文档搜索"
                }
                references.append(ref)
            return references
        except MilvusException as milvus_error:
            last_error = milvus_error
            error_text = str(milvus_error)
            if "Timestamp lag too large" in error_text and attempt < max_retries:
                wait_seconds = retry_delay * attempt
                print(
                    f"[Milvus] Timestamp lag detected, retrying hybrid search "
                    f"(attempt {attempt}/{max_retries}) after {wait_seconds:.2f}s..."
                )
                time.sleep(wait_seconds)
                continue
            break
        except Exception as general_error:  # noqa: BLE001
            last_error = general_error
            break

    if last_error:
        print(f"混合向量搜索失败: {last_error}")
    else:
        print("混合向量搜索失败: 未获取到任何结果")
    return []


def _resolve_setting(config_key: str, default: str) -> str:
    if get_config is None:
        return default
    value = get_config(config_key, default)
    return value if value else default


def connect_to_milvus(
    host: Optional[str] = None,
    port: Optional[str] = None,
    collection_name: Optional[str] = None,
) -> Optional[Collection]:
    """Create or reuse the default Milvus connection and load the requested collection."""
    try:
        host = host or _resolve_setting("milvus.host", "localhost")
        port = port or _resolve_setting("milvus.port", "19530")
        collection_name = collection_name or _resolve_setting("milvus.collection", "hybrid_demo")

        connections.connect("default", host=host, port=port)
        collection = Collection(collection_name)
        collection.load()
        _wait_for_collection_ready(collection_name)
        print(f"成功连接到Milvus集合: {collection_name}")
        return collection
    except Exception as exc:  # noqa: BLE001 - log and recover
        print(f"连接Milvus失败: {exc}")
        return None


def demo_search(col: Optional[Collection], embedding_function, query_text: str = "") -> None:
    """Manual smoke-test helper."""
    if col is None:
        print("集合对象为空，无法进行搜索")
        return

    query_embeddings = embedding_function([query_text])

    print(f"\n=== 搜索查询: '{query_text}' ===")

    dense_results = dense_search(col, query_embeddings["dense"][0], limit=3)
    print("\n密集向量搜索结果: ")
    for idx, result in enumerate(dense_results, 1):
        print(f"{idx}. {result}")
        print("-" * 80)

    sparse_results = sparse_search(col, query_embeddings["sparse"]._getrow(0), limit=3)
    print("\n稀疏向量搜索结果: ")
    for idx, result in enumerate(sparse_results, 1):
        print(f"{idx}. {result}")
        print("-" * 80)

    hybrid_results = hybrid_search(
        col,
        query_embeddings["dense"][0],
        query_embeddings["sparse"]._getrow(0),
        sparse_weight=0.7,
        dense_weight=1.0,
        limit=3,
    )
    print("\n混合搜索结果: ")
    for idx, result in enumerate(hybrid_results, 1):
        print(f"{idx}. {result}")
        print("-" * 80)


if __name__ == "__main__":
    import os
    import sys

    sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

    from database.database_setup import create_embedding_function

    collection = connect_to_milvus()
    if collection:
        embed_fn = create_embedding_function()
        demo_search(collection, embed_fn, "布洛芬的药理作用")
    else:
        print("无法连接到Milvus数据库，请确保数据库正在运行")
