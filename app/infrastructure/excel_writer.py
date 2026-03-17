import xlsxwriter
import os
from typing import List, Dict
from app.domain.models import WordStatistic
from app.core.config import settings

class ExcelReportGenerator:
    def generate(self, stats: Dict[str, WordStatistic], total_lines: int, filename: str) -> str:
        os.makedirs(settings.OUTPUT_DIR, exist_ok=True)
        file_path = os.path.join(settings.OUTPUT_DIR, filename)

        workbook = xlsxwriter.Workbook(file_path)
        worksheet = workbook.add_worksheet("Report")

        # Заголовки
        headers = ["Словоформа", "Всего в документе", "По строкам"]
        worksheet.write_row(0, 0, headers)

        row = 1
        for lemma, stat in stats.items():
            worksheet.write_string(row, 0, lemma)
            worksheet.write_number(row, 1, stat.total_count)
            # Генерируем строку распределения только при записи
            dist_string = stat.get_line_counts_string(total_lines)
            worksheet.write_string(row, 2, dist_string)
            row += 1

        workbook.close()
        return file_path