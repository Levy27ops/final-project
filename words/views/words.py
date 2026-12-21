from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.generic import DeleteView, DetailView, ListView, TemplateView

from ..forms import ExampleFormSet, WordForm
from ..models import Dictionary, Language, Word
from ..services.words import get_random_word, search_words
from .mixins import OwnerQuerysetMixin


class WordListView(ListView):
    """Главная страница: список слов с переводом."""

    template_name = 'words/word_list.html'
    context_object_name = 'words'
    paginate_by = 12

    def get_queryset(self):
        return search_words(self.request.GET.get('q', ''), self.request.GET.get('lang', ''))

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['languages'] = Language.objects.filter(dictionaries__isnull=False).distinct()
        return context


class WordDetailView(DetailView):
    """Страница слова с примерами использования."""

    template_name = 'words/word_detail.html'
    queryset = Word.objects.select_related('dictionary__language', 'dictionary__owner')


class RandomWordView(TemplateView):
    """Случайная карточка при каждом обновлении страницы."""

    template_name = 'words/random_word.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        word = get_random_word(exclude_id=self.request.session.get('last_random'))
        if word:
            self.request.session['last_random'] = word.pk
        context['word'] = word
        return context


def _edit_word(request, word_form_kwargs, title):
    form = WordForm(request.POST or None, **word_form_kwargs)
    formset = ExampleFormSet(request.POST or None, instance=form.instance)
    if request.method == 'POST' and all([form.is_valid(), formset.is_valid()]):
        word = form.save()
        formset.save()
        messages.success(request, 'Слово сохранено.')
        return redirect(word)
    return render(request, 'words/word_form.html',
                  {'form': form, 'formset': formset, 'title': title})


@login_required
def word_create(request, pk):
    dictionary = get_object_or_404(Dictionary, pk=pk, owner=request.user)
    return _edit_word(request, {'dictionary': dictionary}, f'Новое слово в «{dictionary}»')


@login_required
def word_update(request, pk):
    word = get_object_or_404(Word, pk=pk, dictionary__owner=request.user)
    return _edit_word(request, {'instance': word}, f'Изменить «{word.term}»')


class WordDeleteView(OwnerQuerysetMixin, DeleteView):
    model = Word
    owner_lookup = 'dictionary__owner'
    template_name = 'words/confirm_delete.html'

    def get_success_url(self):
        return self.object.dictionary.get_absolute_url()
