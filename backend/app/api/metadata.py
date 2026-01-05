from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional

from app.services.rag import search_metadata, get_table_info, get_all_tables
from app.services.metadata import MetadataService

router = APIRouter()
metadata_service = MetadataService()


class SearchRequest(BaseModel):
    query: str
    limit: int = 10


class SearchResult(BaseModel):
    content: str
    score: float
    metadata: dict


@router.post("/search")
async def search(request: SearchRequest) -> list[SearchResult]:
    """Search metadata by semantic query."""
    results = await search_metadata(request.query, limit=request.limit)
    return [
        SearchResult(
            content=r["content"],
            score=r.get("score", 0),
            metadata=r.get("metadata", {})
        )
        for r in results
    ]


@router.get("/tables")
async def list_tables() -> list[dict]:
    """List all available tables."""
    return await get_all_tables()


@router.get("/tables/{database}/{table_name}")
async def get_table(database: str, table_name: str) -> dict:
    """Get detailed table information."""
    full_name = f"{database}.{table_name}"
    info = await get_table_info(full_name)
    if not info:
        raise HTTPException(status_code=404, detail=f"Table {full_name} not found")
    return info


@router.get("/metrics")
async def list_metrics() -> list[dict]:
    """List all business metrics."""
    return metadata_service.get_all_metrics()


@router.get("/metrics/{metric_name}")
async def get_metric(metric_name: str) -> dict:
    """Get metric definition by name."""
    metric = metadata_service.get_metric(metric_name)
    if not metric:
        raise HTTPException(status_code=404, detail=f"Metric {metric_name} not found")
    return metric
