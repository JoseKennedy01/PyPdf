from django.urls import path

from . import views

app_name = 'conversoes'

urlpatterns = [
    path('', views.pagina_inicial, name='pagina_inicial'),
    path('conversor/', views.conversor, name='conversor'),
    path('organizar-pdf/', views.organizar_pdf, name='organizar_pdf'),
    path('proteger-pdf/', views.proteger_pdf, name='proteger_pdf'),
    path('editor-word/', views.editor_word, name='editor_word'),
    path('editor-word/exportar/', views.exportar_word_editado, name='exportar_word_editado'),
]
