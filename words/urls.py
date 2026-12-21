from django.urls import path

from . import views

app_name = 'words'

urlpatterns = [
    path('', views.WordListView.as_view(), name='word_list'),
    path('words/<int:pk>/', views.WordDetailView.as_view(), name='word_detail'),
    path('words/<int:pk>/edit/', views.word_update, name='word_update'),
    path('words/<int:pk>/delete/', views.WordDeleteView.as_view(), name='word_delete'),
    path('random/', views.RandomWordView.as_view(), name='random_word'),

    path('dictionaries/', views.DictionaryListView.as_view(), name='dictionary_list'),
    path('dictionaries/new/', views.DictionaryCreateView.as_view(), name='dictionary_create'),
    path('dictionaries/<int:pk>/', views.DictionaryDetailView.as_view(), name='dictionary_detail'),
    path('dictionaries/<int:pk>/edit/', views.DictionaryUpdateView.as_view(), name='dictionary_update'),
    path('dictionaries/<int:pk>/delete/', views.DictionaryDeleteView.as_view(), name='dictionary_delete'),
    path('dictionaries/<int:pk>/add-word/', views.word_create, name='word_create'),
    path('dictionaries/<int:pk>/export/', views.export_csv, name='export_csv'),
    path('dictionaries/<int:pk>/import/', views.import_csv, name='import_csv'),
    path('dictionaries/<int:pk>/quiz/', views.QuizView.as_view(), name='quiz'),

    path('progress/', views.ProgressView.as_view(), name='progress'),
]
