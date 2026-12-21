"""Бизнес-логика выборки слов."""
import random

from ..models import Word


def search_words(query='', language_id=''):
    words = Word.objects.select_related('dictionary__language')
    query = query.strip()
    if query:
        # SQLite не умеет icontains для кириллицы, поэтому сравниваем в Python.
        needle = query.casefold()
        ids = [pk for pk, term, translation in words.values_list('pk', 'term', 'translation')
               if needle in term.casefold() or needle in translation.casefold()]
        words = words.filter(pk__in=ids)
    if str(language_id).isdecimal():
        words = words.filter(dictionary__language_id=language_id)
    return words


def get_random_word(exclude_id=None):
    """Случайное слово; по возможности не то же, что в прошлый раз."""
    ids = list(Word.objects.values_list('pk', flat=True))
    if not ids:
        return None
    if len(ids) > 1 and exclude_id in ids:
        ids.remove(exclude_id)
    return Word.objects.select_related('dictionary__language').get(pk=random.choice(ids))
