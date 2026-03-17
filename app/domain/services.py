import os
from typing import Dict
from app.domain.models import WordStatistic
from app.infrastructure.lemmatizer import LemmatizerService

def process_file_logic(file_path: str) -> tuple[Dict[str, WordStatistic], int]:
    """
    Чистая функция обработки. 
    Выполняется в ProcessPoolExecutor, поэтому не блокирует Event Loop.
    """
    lemmatizer = LemmatizerService()
    stats: Dict[str, WordStatistic] = {}
    total_lines = 0

    # Читаем файл построчно (Streaming)
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        for line_index, line in enumerate(f):
            total_lines += 1
            words = line.split()
            
            # Временный счетчик для строки, чтобы не дергать словарь stats много раз
            line_lemmas = {}
            
            for word in words:
                lemma = lemmatizer.normalize(word)
                if not lemma:
                    continue
                
                if lemma not in line_lemmas:
                    line_lemmas[lemma] = 0
                line_lemmas[lemma] += 1

            # Обновляем глобальную статистику
            for lemma, count in line_lemmas.items():
                if lemma not in stats:
                    stats[lemma] = WordStatistic(lemma=lemma)
                
                # Обновляем total
                stats[lemma].total_count += count
                # Обновляем распределение по строкам
                stats[lemma].line_distribution[line_index] = stats[lemma].line_distribution.get(line_index, 0) + count

    return stats, total_lines