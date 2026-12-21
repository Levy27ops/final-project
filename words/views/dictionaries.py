from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from ..forms import DictionaryForm, ImportForm
from ..models import Dictionary
from ..services.csv_io import export_dictionary, import_words
from .mixins import OwnerQuerysetMixin


class DictionaryListView(ListView):
    template_name = 'words/dictionary_list.html'
    context_object_name = 'dictionaries'
    queryset = (Dictionary.objects.select_related('language', 'owner')
                .annotate(word_count=Count('words')).order_by('title'))


class DictionaryDetailView(DetailView):
    template_name = 'words/dictionary_detail.html'
    queryset = Dictionary.objects.select_related('language', 'owner')


class DictionaryFormMixin:
    model = Dictionary
    form_class = DictionaryForm
    template_name = 'words/form.html'

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['owner'] = self.request.user
        return kwargs


class DictionaryCreateView(OwnerQuerysetMixin, DictionaryFormMixin, CreateView):
    extra_context = {'title': 'Новый словарик'}


class DictionaryUpdateView(OwnerQuerysetMixin, DictionaryFormMixin, UpdateView):
    extra_context = {'title': 'Изменить словарик'}


class DictionaryDeleteView(OwnerQuerysetMixin, DeleteView):
    model = Dictionary
    template_name = 'words/confirm_delete.html'
    success_url = reverse_lazy('words:dictionary_list')


def export_csv(request, pk):
    dictionary = get_object_or_404(Dictionary, pk=pk)
    response = HttpResponse(content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = f'attachment; filename="dictionary_{pk}.csv"'
    export_dictionary(dictionary, response)
    return response


@login_required
def import_csv(request, pk):
    dictionary = get_object_or_404(Dictionary, pk=pk, owner=request.user)
    form = ImportForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        added, skipped = import_words(dictionary, form.cleaned_data['file'])
        messages.success(request, f'Добавлено слов: {added}. Пропущено строк: {skipped}.')
        return redirect(dictionary)
    return render(request, 'words/form.html',
                  {'form': form, 'title': f'Импорт в «{dictionary}»'})
