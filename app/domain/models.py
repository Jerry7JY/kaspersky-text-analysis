from dataclasses import dataclass, field
from typing import Dict

@dataclass
class WordStatistic:
    """Агрегат статистики по одной словоформе"""
    lemma: str
    total_count: int = 0
    # Храним только ненулевые значения для экономии памяти: {line_index: count}
    line_distribution: Dict[int, int] = field(default_factory=dict)

    def add_occurrence(self, line_index: int):
        self.total_count += 1
        self.line_distribution[line_index] = self.line_distribution.get(line_index, 0) + 1

    def get_line_counts_string(self, total_lines: int) -> str:
        """Генерирует строку '0,1,32...' на лету, чтобы не хранить её в памяти"""
        counts = []
        for i in range(total_lines):
            counts.append(str(self.line_distribution.get(i, 0)))
        return ",".join(counts)