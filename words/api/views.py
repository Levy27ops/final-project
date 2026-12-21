from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import NotFound
from rest_framework.response import Response

from ..models import Word
from ..services.words import get_random_word
from .serializers import WordSerializer


class WordViewSet(viewsets.ReadOnlyModelViewSet):
    """REST API только для чтения."""

    queryset = (Word.objects.select_related('dictionary__language')
                .prefetch_related('examples').order_by('term', 'pk'))
    serializer_class = WordSerializer

    @action(detail=False)
    def random(self, request):
        word = get_random_word()
        if word is None:
            raise NotFound('Слов пока нет.')
        return Response(self.get_serializer(word).data)
