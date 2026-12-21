from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from words.models import Dictionary, Example, Language, Word

DATA = [
    ('Английский', 'en-US', 'Повседневный английский', 'Слова на каждый день', [
        ('apple', 'яблоко', 'ˈæpl', 'I eat an apple every morning.', 'Я ем яблоко каждое утро.'),
        ('book', 'книга', 'bʊk', 'This book is very interesting.', 'Эта книга очень интересная.'),
        ('friend', 'друг', 'frend', 'My friend lives next door.', 'Мой друг живёт по соседству.'),
        ('window', 'окно', 'ˈwɪndəʊ', 'Please open the window.', 'Пожалуйста, открой окно.'),
        ('journey', 'путешествие', 'ˈdʒɜːni', 'The journey took five hours.', 'Путешествие заняло пять часов.'),
        ('weather', 'погода', 'ˈweðə', 'The weather is nice today.', 'Сегодня хорошая погода.'),
    ]),
    ('Немецкий', 'de-DE', 'Немецкий для начинающих', 'Первые слова', [
        ('Haus', 'дом', 'haʊs', 'Das Haus ist sehr alt.', 'Дом очень старый.'),
        ('Wasser', 'вода', 'ˈvasɐ', 'Ich trinke Wasser.', 'Я пью воду.'),
        ('Schule', 'школа', 'ˈʃuːlə', 'Die Schule beginnt um acht Uhr.', 'Школа начинается в восемь часов.'),
        ('Hund', 'собака', 'hʊnt', 'Der Hund spielt im Garten.', 'Собака играет в саду.'),
    ]),
    ('Французский', 'fr-FR', 'Французская классика', 'Базовая лексика', [
        ('maison', 'дом', 'mɛzɔ̃', 'La maison est grande.', 'Дом большой.'),
        ('chat', 'кот', 'ʃa', 'Le chat dort sur le canapé.', 'Кот спит на диване.'),
        ('soleil', 'солнце', 'sɔlɛj', 'Le soleil brille.', 'Светит солнце.'),
        ('pain', 'хлеб', 'pɛ̃', "J'achète du pain.", 'Я покупаю хлеб.'),
    ]),
]


class Command(BaseCommand):
    help = 'Заполнить базу демонстрационными данными (пользователь demo / demo-pass-123)'

    def handle(self, *args, **options):
        user, created = User.objects.get_or_create(username='demo')
        if created:
            user.set_password('demo-pass-123')
            user.save()
        for name, code, title, description, rows in DATA:
            language, _ = Language.objects.get_or_create(code=code, defaults={'name': name})
            dictionary, _ = Dictionary.objects.get_or_create(
                owner=user, title=title,
                defaults={'language': language, 'description': description})
            for term, translation, transcription, sentence, sentence_ru in rows:
                word, _ = Word.objects.get_or_create(
                    dictionary=dictionary, term=term,
                    defaults={'translation': translation, 'transcription': transcription})
                Example.objects.get_or_create(
                    word=word, sentence=sentence, defaults={'translation': sentence_ru})
        self.stdout.write(self.style.SUCCESS('Готово! Вход: demo / demo-pass-123'))
