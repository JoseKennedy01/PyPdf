from django.contrib.auth import views as visualizacoes_autenticacao
from django.urls import path

from . import views

app_name = 'contas'

urlpatterns = [
    path('cadastro/', views.cadastro, name='cadastro'),
    path(
        'entrar/',
        visualizacoes_autenticacao.LoginView.as_view(
            template_name='contas/entrar.html',
            redirect_authenticated_user=True,
        ),
        name='entrar',
    ),
    path(
        'sair/',
        visualizacoes_autenticacao.LogoutView.as_view(),
        name='sair',
    ),
]
