from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, render
from django.views import View
from django.views.generic import ListView

from ..models import Dictionary, Word, WordProgress
from ..services.quiz import build_question, check_answer


class QuizView(View):
    """Тренировка: выбрать правильный перевод."""

    def get(self, request, pk):
        return self._render(request, get_object_or_404(Dictionary, pk=pk))

    def post(self, request, pk):
        dictionary = get_object_or_404(Dictionary, pk=pk)
        word_id = request.POST.get('word', '')
        word = get_object_or_404(Word, pk=word_id if word_id.isdecimal() else 0,
                                 dictionary=dictionary)
        answer = request.POST.get('answer', '')
        result = {'word': word, 'answer': answer,
                  'is_correct': check_answer(request.user, word, answer)}
        return self._render(request, dictionary, result)

    def _render(self, request, dictionary, result=None):
        question = build_question(dictionary, exclude_id=result['word'].pk if result else None)
        context = {'dictionary': dictionary, 'result': result}
        if question:
            context['word'], context['options'] = question
        return render(request, 'words/quiz.html', context)


class ProgressView(LoginRequiredMixin, ListView):
    template_name = 'words/progress.html'
    context_object_name = 'items'

    def get_queryset(self):
        return (WordProgress.objects.filter(user=self.request.user)
                .select_related('word__dictionary').order_by('-wrong', 'word__term'))
