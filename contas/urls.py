from django.contrib.auth.views import LogoutView
from django.urls import path

from . import views

app_name = 'contas'

urlpatterns = [
    path('cadastro/', views.cadastro, name='cadastro'),
    path(
        'entrar/',
        views.EntrarView.as_view(),
        name='entrar',
    ),
    path(
        'sair/',
        LogoutView.as_view(),
        name='sair',
    ),
]
