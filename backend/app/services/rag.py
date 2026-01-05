import chromadb
from chromadb.config import Settings
from typing import Optional
import json
import os

from app.core.config import get_settings

settings = get_settings()

# Initialize Chroma client
chroma_client = chromadb.Client(Settings(
    chroma_db_impl="duckdb+parquet",
    persist_directory=settings.chroma_persist_dir,
    anonymized_telemetry=False,
))

# Collections
tables_collection = None
metrics_collection = None


def get_tables_collection():
    """Get or create tables collection."""
    global tables_collection
    if tables_collection is None:
        tables_collection = chroma_client.get_or_create_collection(
            name="tables",
            metadata={"description": "Table and column metadata"}
        )
    return tables_collection


def get_metrics_collection():
    """Get or create metrics collection."""
    global metrics_collection
    if metrics_collection is None:
        metrics_collection = chroma_client.get_or_create_collection(
            name="metrics",
            metadata={"description": "Business metrics definitions"}
        )
    return metrics_collection


async def search_metadata(query: str, limit: int = 5) -> list[dict]:
    """Search metadata using semantic search."""
    collection = get_tables_collection()

    try:
        results = collection.query(
            query_texts=[query],
            n_results=limit,
        )

        if not results or not results['documents']:
            return []

        output = []
        for i, doc in enumerate(results['documents'][0]):
            output.append({
                "content": doc,
                "score": 1 - results['distances'][0][i] if results['distances'] else 0,
                "metadata": results['metadatas'][0][i] if results['metadatas'] else {},
            })
        return output
    except Exception as e:
        print(f"Search error: {e}")
        return []


async def get_table_info(full_name: str) -> Optional[dict]:
    """Get detailed table information."""
    collection = get_tables_collection()

    try:
        results = collection.get(
            where={"full_name": full_name},
            include=["documents", "metadatas"]
        )

        if results and results['documents']:
            return {
                "content": results['documents'][0],
                "metadata": results['metadatas'][0] if results['metadatas'] else {},
            }
    except Exception:
        pass
    return None


async def get_all_tables() -> list[dict]:
    """Get all tables metadata."""
    collection = get_tables_collection()

    try:
        results = collection.get(include=["documents", "metadatas"])
        tables = []
        for i, doc in enumerate(results['documents']):
            meta = results['metadatas'][i] if results['metadatas'] else {}
            if meta.get("type") == "table":
                tables.append({
                    "full_name": meta.get("full_name", ""),
                    "comment": meta.get("comment", ""),
                    "tags": meta.get("tags", []),
                })
        return tables
    except Exception:
        return []


async def add_table_metadata(table: dict):
    """Add table metadata to vector store."""
    collection = get_tables_collection()

    # Build searchable document
    doc_parts = [
        f"表名: {table['database']}.{table['name']}",
        f"说明: {table.get('comment', '')}",
    ]

    if table.get('columns'):
        col_strs = [f"{c['name']}({c.get('comment', c['data_type'])})" for c in table['columns']]
        doc_parts.append(f"字段: {', '.join(col_strs)}")

    if table.get('tags'):
        doc_parts.append(f"标签: {', '.join(table['tags'])}")

    document = "\n".join(doc_parts)
    full_name = f"{table['database']}.{table['name']}"

    collection.upsert(
        ids=[full_name],
        documents=[document],
        metadatas=[{
            "type": "table",
            "full_name": full_name,
            "database": table['database'],
            "name": table['name'],
            "comment": table.get('comment', ''),
            "tags": json.dumps(table.get('tags', [])),
        }]
    )

    # Also add columns as separate documents
    for col in table.get('columns', []):
        col_id = f"{full_name}.{col['name']}"
        col_doc = f"字段 {full_name}.{col['name']}: {col.get('comment', col['data_type'])}"
        collection.upsert(
            ids=[col_id],
            documents=[col_doc],
            metadatas=[{
                "type": "column",
                "table": full_name,
                "name": col['name'],
                "data_type": col['data_type'],
                "comment": col.get('comment', ''),
            }]
        )


async def add_metric_metadata(metric: dict):
    """Add metric definition to vector store."""
    collection = get_metrics_collection()

    doc = f"""指标: {metric['chinese_name']}({metric['name']})
定义: {metric['definition']}
计算方式: {metric['sql_expression']}
数据源: {metric['data_source']}
注意事项: {metric.get('notes', '')}"""

    collection.upsert(
        ids=[metric['name']],
        documents=[doc],
        metadatas=[{
            "type": "metric",
            "name": metric['name'],
            "chinese_name": metric['chinese_name'],
            "data_source": metric['data_source'],
        }]
    )
