from django.conf import settings
from django.db import models
from django.urls import reverse


class Language(models.Model):
    name = models.CharField('название', max_length=50, unique=True)
    code = models.CharField('код для озвучки', max_length=10, unique=True,
                            help_text='Например: en-US, de-DE, fr-FR')

    class Meta:
        ordering = ['name']
        verbose_name = 'язык'
        verbose_name_plural = 'языки'

    def __str__(self):
        return self.name


class Dictionary(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                              related_name='dictionaries', verbose_name='владелец')
    language = models.ForeignKey(Language, on_delete=models.PROTECT,
                                 related_name='dictionaries', verbose_name='язык')
    title = models.CharField('название', max_length=100)
    description = models.TextField('описание', blank=True)
    created_at = models.DateTimeField('создан', auto_now_add=True)

    class Meta:
        ordering = ['title']
        verbose_name = 'словарик'
        verbose_name_plural = 'словарики'
        constraints = [
            models.UniqueConstraint(fields=['owner', 'title'], name='unique_dictionary_per_owner'),
        ]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('words:dictionary_detail', args=[self.pk])


class Word(models.Model):
    dictionary = models.ForeignKey(Dictionary, on_delete=models.CASCADE,
                                   related_name='words', verbose_name='словарик')
    term = models.CharField('слово', max_length=100)
    translation = models.CharField('перевод', max_length=200)
    transcription = models.CharField('транскрипция', max_length=100, blank=True)
    created_at = models.DateTimeField('добавлено', auto_now_add=True)

    class Meta:
        ordering = ['term']
        verbose_name = 'слово'
        verbose_name_plural = 'слова'
        constraints = [
            models.UniqueConstraint(fields=['dictionary', 'term'], name='unique_term_per_dictionary'),
        ]

    def __str__(self):
        return f'{self.term} — {self.translation}'

    def get_absolute_url(self):
        return reverse('words:word_detail', args=[self.pk])


class Example(models.Model):
    word = models.ForeignKey(Word, on_delete=models.CASCADE,
                             related_name='examples', verbose_name='слово')
    sentence = models.CharField('предложение', max_length=300)
    translation = models.CharField('перевод предложения', max_length=300, blank=True)

    class Meta:
        ordering = ['pk']
        verbose_name = 'пример'
        verbose_name_plural = 'примеры'

    def __str__(self):
        return self.sentence


class WordProgress(models.Model):
    """Результаты тренировки: свои для каждой пары «пользователь — слово»."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                             related_name='progress', verbose_name='пользователь')
    word = models.ForeignKey(Word, on_delete=models.CASCADE,
                             related_name='progress', verbose_name='слово')
    correct = models.PositiveIntegerField('верных ответов', default=0)
    wrong = models.PositiveIntegerField('ошибок', default=0)

    class Meta:
        verbose_name = 'прогресс'
        verbose_name_plural = 'прогресс'
        constraints = [
            models.UniqueConstraint(fields=['user', 'word'], name='unique_progress'),
        ]

    def __str__(self):
        return f'{self.user}: {self.word.term}'

    @property
    def accuracy(self):
        total = self.correct + self.wrong
        return round(self.correct * 100 / total) if total else 0
