# app/infrastructure/lemmatizer.py
import re

class LemmatizerService:
    """
    Упрощённый лемматизатор без внешних зависимостей.
    Работает на Python 3.14 без pkg_resources.
    """
    
    def __init__(self):
        pass
    
    def normalize(self, text: str) -> str:
        """
        Приводит слово к начальной форме (очень базово).
        Для продакшена используйте pymorphy2 с Python 3.11-3.12
        """
        # Оставляем только буквы (кириллица + латиница)
        word = re.sub(r'[^а-яА-ЯёЁa-zA-Z-]', '', text).lower()
        
        if not word or len(word) < 3:
            return ""
        
        # Простые правила для русских окончаний
        lemma = self._simple_lemmatize(word)
        return lemma
    
    def _simple_lemmatize(self, word: str) -> str:
        """Базовая эвристика для русских слов"""
        # Существительные, прилагательные
        endings_to_strip = [
            'ами', 'ями', 'ах', 'ях', 'ами', 'ими',
            'ому', 'ему', 'ому', 'его', 'ого',
            'ой', 'ей', 'ую', 'юю', 'ым', 'ем',
            'ом', 'ем', 'ам', 'ям', 'ах', 'ях',
            'ой', 'ей', 'ой', 'ой',
            'ов', 'ев', 'ин', 'ын',
            'у', 'ю', 'е', 'и', 'ы', 'о', 'э',
            'а', 'я',
        ]
        
        # Глагольные окончания
        verb_endings = [
            'ться', 'тся', 'ть', 'ти',
            'ешь', 'ёшь', 'ете', 'ёте',
            'ет', 'ёт', 'ем', 'ём',
            'ут', 'ют', 'ат', 'ят',
            'ил', 'ит', 'им', 'ите',
            'ел', 'ет', 'ем', 'ете',
        ]
        
        # Пробуем убрать окончания
        for ending in verb_endings + endings_to_strip:
            if word.endswith(ending) and len(word) > len(ending) + 2:
                return word[:-len(ending)]
        
        return word