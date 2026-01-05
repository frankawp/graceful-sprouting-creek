from pydantic import BaseModel, Field
from typing import Optional


class Column(BaseModel):
    """Column metadata model."""

    name: str = Field(..., description="Column name")
    data_type: str = Field(..., description="Column data type")
    comment: Optional[str] = Field(None, description="Column description")
    is_partition: bool = Field(False, description="Is partition column")
    example_values: Optional[list[str]] = Field(None, description="Example values")


class Table(BaseModel):
    """Table metadata model."""

    database: str = Field(..., description="Database/schema name")
    name: str = Field(..., description="Table name")
    comment: Optional[str] = Field(None, description="Table description")
    columns: list[Column] = Field(default_factory=list, description="Table columns")
    tags: list[str] = Field(default_factory=list, description="Business tags")
    sample_sql: Optional[str] = Field(None, description="Example SQL query")

    @property
    def full_name(self) -> str:
        """Get full table name with database."""
        return f"{self.database}.{self.name}"


class JoinPattern(BaseModel):
    """Common join pattern between tables."""

    left_table: str = Field(..., description="Left table full name")
    right_table: str = Field(..., description="Right table full name")
    join_condition: str = Field(..., description="JOIN condition")
    description: Optional[str] = Field(None, description="Join description")


class Metric(BaseModel):
    """Business metric definition."""

    name: str = Field(..., description="Metric name")
    chinese_name: str = Field(..., description="Chinese name")
    definition: str = Field(..., description="Business definition")
    sql_expression: str = Field(..., description="SQL expression")
    data_source: str = Field(..., description="Source table")
    filters: Optional[str] = Field(None, description="Filter conditions")
    notes: Optional[str] = Field(None, description="Additional notes")
