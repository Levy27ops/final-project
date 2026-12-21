from django.contrib import admin

from .models import Dictionary, Example, Language, Word, WordProgress


class ExampleInline(admin.TabularInline):
    model = Example
    extra = 1


@admin.register(Word)
class WordAdmin(admin.ModelAdmin):
    list_display = ('term', 'translation', 'dictionary')
    list_filter = ('dictionary__language', 'dictionary')
    search_fields = ('term', 'translation')
    inlines = [ExampleInline]


@admin.register(Dictionary)
class DictionaryAdmin(admin.ModelAdmin):
    list_display = ('title', 'language', 'owner')
    list_filter = ('language',)


admin.site.register(Language)
admin.site.register(WordProgress)
