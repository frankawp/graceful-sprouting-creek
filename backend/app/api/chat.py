from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import Optional
import json

from app.core.llm import chat_completion, chat_completion_stream
from app.services.rag import search_metadata
from app.services.sql_parser import parse_sql, extract_tables

router = APIRouter()


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    messages: list[ChatMessage]
    context_sql: Optional[str] = None
    stream: bool = False


class ChatResponse(BaseModel):
    content: str
    metadata_refs: Optional[list[dict]] = None


SYSTEM_PROMPT = """你是一个专业的数据分析SQL助手。你的职责是：
1. 帮助用户查找相关的数据表和字段
2. 解释SQL查询的业务含义
3. 回答指标口径相关问题
4. 提供SQL编写建议

回答要求：
- 简洁专业，直接回答问题
- 涉及表/字段时，给出完整的表名和字段说明
- 涉及指标时，说明计算口径和注意事项
"""


@router.post("/", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Handle chat request with RAG."""
    user_message = request.messages[-1].content if request.messages else ""

    # Search relevant metadata
    metadata_results = await search_metadata(user_message)

    # Build context
    context_parts = []
    if metadata_results:
        context_parts.append("相关元数据信息：")
        for item in metadata_results[:5]:
            context_parts.append(f"- {item['content']}")

    if request.context_sql:
        tables = extract_tables(request.context_sql)
        context_parts.append(f"\n当前SQL涉及的表：{', '.join(tables)}")

    context = "\n".join(context_parts)

    # Build messages
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    if context:
        messages.append({"role": "system", "content": f"参考信息：\n{context}"})

    for msg in request.messages:
        messages.append({"role": msg.role, "content": msg.content})

    if request.stream:
        async def generate():
            async for chunk in chat_completion_stream(messages):
                yield f"data: {json.dumps({'content': chunk})}\n\n"
            yield "data: [DONE]\n\n"

        return StreamingResponse(generate(), media_type="text/event-stream")

    response = await chat_completion(messages)
    return ChatResponse(content=response, metadata_refs=metadata_results[:3] if metadata_results else None)
