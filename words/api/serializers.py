from rest_framework import serializers

from ..models import Example, Word


class ExampleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Example
        fields = ['sentence', 'translation']


class WordSerializer(serializers.ModelSerializer):
    language = serializers.CharField(source='dictionary.language.name', read_only=True)
    examples = ExampleSerializer(many=True, read_only=True)

    class Meta:
        model = Word
        fields = ['id', 'term', 'translation', 'transcription', 'dictionary', 'language', 'examples']
