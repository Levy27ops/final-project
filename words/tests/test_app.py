from io import StringIO

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from words.models import Dictionary, Word, WordProgress


class AppTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed', stdout=StringIO())
        cls.owner = User.objects.get(username='demo')
        cls.stranger = User.objects.create_user('other', password='x-Pass-12345')
        cls.word = Word.objects.get(term='apple')
        cls.dictionary = cls.word.dictionary

    def test_required_pages(self):
        self.assertContains(self.client.get('/'), 'apple')
        self.assertContains(self.client.get(self.word.get_absolute_url()), 'I eat an apple')
        self.assertEqual(self.client.get('/random/').status_code, 200)

    def test_random_word_changes_on_refresh(self):
        first = self.client.get('/random/').context['word']
        second = self.client.get('/random/').context['word']
        self.assertNotEqual(first, second)

    def test_empty_database(self):
        Word.objects.all().delete()
        self.assertContains(self.client.get('/random/'), 'ещё нет слов')

    def test_search_ignores_case_in_russian(self):
        self.assertContains(self.client.get('/', {'q': 'ЯБЛОКО'}), 'apple')

    def test_bad_filter_does_not_crash(self):
        self.assertEqual(self.client.get('/', {'lang': 'abc', 'page': '1'}).status_code, 200)

    def test_only_owner_can_edit(self):
        url = reverse('words:word_update', args=[self.word.pk])
        self.assertEqual(self.client.get(url).status_code, 302)
        self.client.force_login(self.stranger)
        for name, pk in [('word_update', self.word.pk), ('word_delete', self.word.pk),
                         ('word_create', self.dictionary.pk), ('import_csv', self.dictionary.pk),
                         ('dictionary_update', self.dictionary.pk),
                         ('dictionary_delete', self.dictionary.pk)]:
            self.assertEqual(self.client.get(reverse(f'words:{name}', args=[pk])).status_code, 404, name)

    def test_create_dictionary_and_word_with_example(self):
        self.client.force_login(self.stranger)
        data = {'title': 'Мой', 'language': self.dictionary.language_id}
        self.client.post(reverse('words:dictionary_create'), data)
        mine = Dictionary.objects.get(title='Мой')
        self.assertContains(self.client.post(reverse('words:dictionary_create'), data), 'уже есть')
        self.client.post(reverse('words:word_create', args=[mine.pk]), {
            'term': 'cat', 'translation': 'кот',
            'examples-TOTAL_FORMS': 1, 'examples-INITIAL_FORMS': 0,
            'examples-0-sentence': 'A cat sleeps.'})
        self.assertEqual(Word.objects.get(dictionary=mine).examples.count(), 1)

    def test_quiz_saves_progress(self):
        self.client.force_login(self.owner)
        url = reverse('words:quiz', args=[self.dictionary.pk])
        self.assertEqual(len(self.client.get(url).context['options']), 4)
        self.client.post(url, {'word': self.word.pk, 'answer': 'яблоко'})
        self.client.post(url, {'word': self.word.pk, 'answer': 'нет'})
        progress = WordProgress.objects.get(user=self.owner, word=self.word)
        self.assertEqual((progress.correct, progress.wrong, progress.accuracy), (1, 1, 50))
        self.assertContains(self.client.get('/progress/'), '50%')

    def test_csv_export_and_import(self):
        url = reverse('words:export_csv', args=[self.dictionary.pk])
        self.assertIn('apple;яблоко', self.client.get(url).content.decode('utf-8-sig'))
        self.client.force_login(self.owner)
        file = SimpleUploadedFile('a.csv', 'слово;перевод\nsun;солнце\napple;яблоко\n'.encode())
        self.client.post(reverse('words:import_csv', args=[self.dictionary.pk]), {'file': file})
        self.assertTrue(Word.objects.filter(term='sun').exists())

    def test_api(self):
        self.assertEqual(self.client.get('/api/words/').json()['count'], 14)
        self.assertIn('term', self.client.get('/api/words/random/').json())

    def test_register(self):
        response = self.client.post('/accounts/register/', {
            'username': 'newbie', 'password1': 'Str0ng-pass-77', 'password2': 'Str0ng-pass-77'})
        self.assertRedirects(response, '/dictionaries/')
