from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional

from app.services.sql_parser import parse_sql, extract_tables, format_sql
from app.services.rag import search_metadata
from app.core.llm import chat_completion

router = APIRouter()


class SQLExplainRequest(BaseModel):
    sql: str
    detailed: bool = False


class SQLExplainResponse(BaseModel):
    summary: str
    tables: list[str]
    steps: Optional[list[str]] = None
    table_info: Optional[list[dict]] = None


class SQLDiagnoseRequest(BaseModel):
    sql: str
    error_message: str


class SQLDiagnoseResponse(BaseModel):
    cause: str
    suggestion: str
    fixed_sql: Optional[str] = None


class SQLFormatRequest(BaseModel):
    sql: str


@router.post("/explain", response_model=SQLExplainResponse)
async def explain_sql(request: SQLExplainRequest):
    """Explain SQL query in natural language."""
    tables = extract_tables(request.sql)

    # Get table metadata
    table_info = []
    for table in tables:
        results = await search_metadata(table, limit=1)
        if results:
            table_info.append(results[0])

    # Build prompt for LLM
    prompt = f"""请解释以下SQL查询的业务含义：

```sql
{request.sql}
```

涉及的表信息：
{chr(10).join([f"- {t.get('content', t)}" for t in table_info]) if table_info else "无元数据信息"}

要求：
1. 用简洁的语言说明这段SQL在做什么
2. 分步骤解释主要逻辑
3. 不要逐行翻译SQL语法
"""

    messages = [{"role": "user", "content": prompt}]
    explanation = await chat_completion(messages, temperature=0.3)

    # Parse steps from explanation
    steps = None
    if request.detailed:
        lines = explanation.split("\n")
        steps = [line.strip() for line in lines if line.strip().startswith(("1", "2", "3", "4", "5", "-"))]

    return SQLExplainResponse(
        summary=explanation,
        tables=tables,
        steps=steps if steps else None,
        table_info=table_info if table_info else None
    )


@router.post("/diagnose", response_model=SQLDiagnoseResponse)
async def diagnose_sql(request: SQLDiagnoseRequest):
    """Diagnose SQL error and suggest fix."""
    tables = extract_tables(request.sql)

    # Get table metadata for context
    table_info = []
    for table in tables:
        results = await search_metadata(table, limit=1)
        if results:
            table_info.append(results[0])

    prompt = f"""分析以下SQL的报错原因并给出修复建议：

SQL:
```sql
{request.sql}
```

错误信息：
{request.error_message}

相关表信息：
{chr(10).join([f"- {t.get('content', t)}" for t in table_info]) if table_info else "无元数据信息"}

请回答：
1. 错误原因（一句话）
2. 修复建议
3. 如果可以，给出修正后的SQL
"""

    messages = [{"role": "user", "content": prompt}]
    response = await chat_completion(messages, temperature=0.2)

    return SQLDiagnoseResponse(
        cause=response.split("\n")[0] if response else "无法确定错误原因",
        suggestion=response,
        fixed_sql=None  # Could be parsed from response
    )


@router.post("/format")
async def format_sql_endpoint(request: SQLFormatRequest) -> dict:
    """Format SQL query."""
    formatted = format_sql(request.sql)
    return {"formatted_sql": formatted}
