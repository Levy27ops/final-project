"""Бизнес-логика тренировки с выбором ответа."""
import random

from django.db.models import F

from ..models import Word, WordProgress

OPTIONS_COUNT = 4


def build_question(dictionary, exclude_id=None):
    """Вернуть (слово, варианты перевода) или None, если слов слишком мало."""
    words = list(dictionary.words.all())
    if len({w.translation for w in words}) < 2:
        return None
    candidates = [w for w in words if w.pk != exclude_id]
    word = random.choice(candidates)
    others = list({w.translation for w in words} - {word.translation})
    options = random.sample(others, min(OPTIONS_COUNT - 1, len(others)))
    options.append(word.translation)
    random.shuffle(options)
    return word, options


def check_answer(user, word: Word, answer):
    """Проверить ответ и сохранить прогресс авторизованного пользователя."""
    is_correct = answer == word.translation
    if user.is_authenticated:
        progress, _ = WordProgress.objects.get_or_create(user=user, word=word)
        field = 'correct' if is_correct else 'wrong'
        WordProgress.objects.filter(pk=progress.pk).update(**{field: F(field) + 1})
    return is_correct
