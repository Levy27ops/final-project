from django import forms

from .models import Dictionary, Example, Word


class DictionaryForm(forms.ModelForm):
    class Meta:
        model = Dictionary
        fields = ['title', 'language', 'description']
        widgets = {'description': forms.Textarea(attrs={'rows': 3})}

    def __init__(self, *args, owner, **kwargs):
        super().__init__(*args, **kwargs)
        self.instance.owner = owner

    def clean_title(self):
        title = self.cleaned_data['title']
        duplicates = Dictionary.objects.filter(owner=self.instance.owner, title=title)
        if duplicates.exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError('У вас уже есть словарик с таким названием.')
        return title


class WordForm(forms.ModelForm):
    class Meta:
        model = Word
        fields = ['term', 'translation', 'transcription']

    def __init__(self, *args, dictionary=None, **kwargs):
        super().__init__(*args, **kwargs)
        if dictionary:
            self.instance.dictionary = dictionary

    def clean_term(self):
        term = self.cleaned_data['term']
        duplicates = Word.objects.filter(dictionary=self.instance.dictionary, term=term)
        if duplicates.exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError('Это слово уже есть в словарике.')
        return term


ExampleFormSet = forms.inlineformset_factory(
    Word, Example, fields=['sentence', 'translation'], extra=2, can_delete=True,
)


class ImportForm(forms.Form):
    file = forms.FileField(label='CSV-файл (слово;перевод;транскрипция)')

    def clean_file(self):
        file = self.cleaned_data['file']
        if file.size > 1024 * 1024:
            raise forms.ValidationError('Файл больше 1 МБ.')
        try:
            file.read().decode('utf-8-sig')
        except UnicodeDecodeError:
            raise forms.ValidationError('Сохраните файл в кодировке UTF-8.')
        file.seek(0)
        return file
