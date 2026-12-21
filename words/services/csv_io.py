"""Импорт и экспорт словариков в CSV."""
import csv
import io

from django.db import transaction

from ..models import Word

HEADER = ['слово', 'перевод', 'транскрипция']


def export_dictionary(dictionary, stream):
    stream.write('﻿')  # чтобы Excel правильно открыл кириллицу
    writer = csv.writer(stream, delimiter=';')
    writer.writerow(HEADER)
    for word in dictionary.words.all():
        writer.writerow([word.term, word.translation, word.transcription])


@transaction.atomic
def import_words(dictionary, uploaded_file):
    """Добавить слова из CSV. Вернуть (добавлено, пропущено)."""
    text = uploaded_file.read().decode('utf-8-sig')
    added = skipped = 0
    for row in csv.reader(io.StringIO(text), delimiter=';'):
        cells = [c.strip() for c in row] + ['', '', '']
        term, translation, transcription = cells[:3]
        if [term.lower(), translation.lower()] == HEADER[:2]:
            continue
        if (not term or not translation or len(term) > 100
                or len(translation) > 200 or len(transcription) > 100):
            skipped += bool(any(cells))
            continue
        _, created = Word.objects.get_or_create(
            dictionary=dictionary, term=term,
            defaults={'translation': translation, 'transcription': transcription},
        )
        added += created
        skipped += not created
    return added, skipped
