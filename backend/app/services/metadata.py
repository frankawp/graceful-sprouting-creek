import json
import os
from typing import Optional
from pathlib import Path

from app.models.metadata import Table, Metric, JoinPattern


class MetadataService:
    """Service for managing metadata."""

    def __init__(self):
        self.data_dir = Path(__file__).parent.parent.parent / "data" / "metadata"
        self.tables: dict[str, Table] = {}
        self.metrics: dict[str, Metric] = {}
        self.join_patterns: list[JoinPattern] = []
        self._load_data()

    def _load_data(self):
        """Load metadata from JSON files."""
        # Load tables
        tables_file = self.data_dir / "tables.json"
        if tables_file.exists():
            with open(tables_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                for t in data:
                    table = Table(**t)
                    self.tables[table.full_name] = table

        # Load metrics
        metrics_file = self.data_dir / "metrics.json"
        if metrics_file.exists():
            with open(metrics_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                for m in data:
                    metric = Metric(**m)
                    self.metrics[metric.name] = metric

        # Load join patterns
        joins_file = self.data_dir / "joins.json"
        if joins_file.exists():
            with open(joins_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.join_patterns = [JoinPattern(**j) for j in data]

    def get_table(self, full_name: str) -> Optional[Table]:
        """Get table by full name."""
        return self.tables.get(full_name)

    def get_all_tables(self) -> list[Table]:
        """Get all tables."""
        return list(self.tables.values())

    def search_tables(self, keyword: str) -> list[Table]:
        """Search tables by keyword."""
        keyword = keyword.lower()
        results = []
        for table in self.tables.values():
            if keyword in table.name.lower() or keyword in (table.comment or "").lower():
                results.append(table)
            elif any(keyword in tag.lower() for tag in table.tags):
                results.append(table)
        return results

    def get_metric(self, name: str) -> Optional[dict]:
        """Get metric by name."""
        metric = self.metrics.get(name)
        if metric:
            return metric.model_dump()

        # Try search by Chinese name
        for m in self.metrics.values():
            if name in m.chinese_name:
                return m.model_dump()
        return None

    def get_all_metrics(self) -> list[dict]:
        """Get all metrics."""
        return [m.model_dump() for m in self.metrics.values()]

    def get_join_patterns(self, table_name: str) -> list[JoinPattern]:
        """Get common join patterns for a table."""
        return [
            j for j in self.join_patterns
            if table_name in j.left_table or table_name in j.right_table
        ]
