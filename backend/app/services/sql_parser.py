import sqlparse
from sqlparse.sql import IdentifierList, Identifier, Where, Parenthesis
from sqlparse.tokens import Keyword, DML
import re


def parse_sql(sql: str) -> dict:
    """Parse SQL and return structured information."""
    parsed = sqlparse.parse(sql)
    if not parsed:
        return {"error": "Invalid SQL"}

    stmt = parsed[0]
    result = {
        "type": stmt.get_type(),
        "tables": extract_tables(sql),
        "columns": extract_columns(sql),
        "has_where": has_where_clause(stmt),
        "has_group_by": has_group_by(sql),
        "has_join": has_join(sql),
    }
    return result


def extract_tables(sql: str) -> list[str]:
    """Extract table names from SQL."""
    tables = set()

    # Pattern for FROM and JOIN clauses
    patterns = [
        r'\bFROM\s+([`\w.]+)',
        r'\bJOIN\s+([`\w.]+)',
        r'\bINTO\s+([`\w.]+)',
        r'\bUPDATE\s+([`\w.]+)',
    ]

    sql_upper = sql.upper()
    sql_clean = sql

    for pattern in patterns:
        matches = re.findall(pattern, sql, re.IGNORECASE)
        for match in matches:
            # Clean up table name
            table = match.strip('`').strip()
            if table and not table.upper() in ('SELECT', 'WHERE', 'AND', 'OR'):
                tables.add(table)

    return list(tables)


def extract_columns(sql: str) -> list[str]:
    """Extract column names from SELECT clause."""
    columns = []

    # Simple regex for SELECT columns
    match = re.search(r'SELECT\s+(.*?)\s+FROM', sql, re.IGNORECASE | re.DOTALL)
    if match:
        select_part = match.group(1)
        # Split by comma, handling nested parentheses
        depth = 0
        current = []
        for char in select_part:
            if char == '(':
                depth += 1
            elif char == ')':
                depth -= 1
            elif char == ',' and depth == 0:
                col = ''.join(current).strip()
                if col and col != '*':
                    # Extract alias or column name
                    alias_match = re.search(r'\bAS\s+(\w+)\s*$', col, re.IGNORECASE)
                    if alias_match:
                        columns.append(alias_match.group(1))
                    else:
                        columns.append(col.split('.')[-1].strip())
                current = []
                continue
            current.append(char)

        # Last column
        if current:
            col = ''.join(current).strip()
            if col and col != '*':
                alias_match = re.search(r'\bAS\s+(\w+)\s*$', col, re.IGNORECASE)
                if alias_match:
                    columns.append(alias_match.group(1))
                else:
                    columns.append(col.split('.')[-1].strip())

    return columns


def has_where_clause(stmt) -> bool:
    """Check if statement has WHERE clause."""
    for token in stmt.tokens:
        if isinstance(token, Where):
            return True
    return False


def has_group_by(sql: str) -> bool:
    """Check if SQL has GROUP BY."""
    return bool(re.search(r'\bGROUP\s+BY\b', sql, re.IGNORECASE))


def has_join(sql: str) -> bool:
    """Check if SQL has JOIN."""
    return bool(re.search(r'\bJOIN\b', sql, re.IGNORECASE))


def format_sql(sql: str) -> str:
    """Format SQL with proper indentation."""
    return sqlparse.format(
        sql,
        reindent=True,
        keyword_case='upper',
        indent_width=2,
    )


def get_sql_type(sql: str) -> str:
    """Get SQL statement type."""
    parsed = sqlparse.parse(sql)
    if parsed:
        return parsed[0].get_type()
    return "UNKNOWN"
