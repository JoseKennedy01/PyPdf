from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.views import LoginView
from django.shortcuts import redirect, render

from .forms import FormularioCadastro
from .retornos import CHAVE_DESTINO_AUTENTICACAO, destino_retorno_seguro


class EntrarView(LoginView):
    template_name = 'contas/entrar.html'
    redirect_authenticated_user = True

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        destino_informado = self.get_redirect_url()

        if destino_informado:
            destino = destino_retorno_seguro(self.request, destino_informado)
            if destino:
                self.request.session[CHAVE_DESTINO_AUTENTICACAO] = destino
            else:
                self.request.session.pop(CHAVE_DESTINO_AUTENTICACAO, None)
        elif 'next' not in self.request.GET and 'next' not in self.request.POST:
            destino = destino_retorno_seguro(
                self.request,
                self.request.session.get(CHAVE_DESTINO_AUTENTICACAO),
            )
        else:
            destino = None
            self.request.session.pop(CHAVE_DESTINO_AUTENTICACAO, None)

        contexto['next'] = destino or ''
        return contexto

    def get_success_url(self):
        if 'next' in self.request.POST:
            destino_informado = self.request.POST.get('next')
            destino = destino_retorno_seguro(self.request, destino_informado)
            if not destino:
                self.request.session.pop(CHAVE_DESTINO_AUTENTICACAO, None)
                return super().get_success_url()
            return destino

        destino_informado = self.request.GET.get('next')
        if destino_informado:
            destino = destino_retorno_seguro(self.request, destino_informado)
            if destino:
                return destino
            self.request.session.pop(CHAVE_DESTINO_AUTENTICACAO, None)
            return super().get_success_url()

        destino = destino_retorno_seguro(
            self.request,
            self.request.session.get(CHAVE_DESTINO_AUTENTICACAO),
        )
        return destino or super().get_success_url()

    def form_valid(self, form):
        resposta = super().form_valid(form)
        self.request.session.pop(CHAVE_DESTINO_AUTENTICACAO, None)
        return resposta


def obter_destino_cadastro(request):
    """Obtém um destino local do formulário ou da sessão temporária."""
    destino_informado = request.POST.get('next') or request.GET.get('next')
    if destino_informado:
        destino = destino_retorno_seguro(request, destino_informado)
        if destino:
            request.session[CHAVE_DESTINO_AUTENTICACAO] = destino
            return destino
        request.session.pop(CHAVE_DESTINO_AUTENTICACAO, None)
        return None

    destino = destino_retorno_seguro(
        request,
        request.session.get(CHAVE_DESTINO_AUTENTICACAO),
    )
    if not destino:
        request.session.pop(CHAVE_DESTINO_AUTENTICACAO, None)
    return destino


def cadastro(request):
    destino = obter_destino_cadastro(request)
    if request.user.is_authenticated:
        request.session.pop(CHAVE_DESTINO_AUTENTICACAO, None)
        return redirect(destino or 'conversoes:pagina_inicial')

    formulario = FormularioCadastro(request.POST or None)
    if request.method == 'POST' and formulario.is_valid():
        usuario = formulario.save()
        login(request, usuario)
        messages.success(request, 'Sua conta foi criada.')
        request.session.pop(CHAVE_DESTINO_AUTENTICACAO, None)
        return redirect(destino or 'conversoes:pagina_inicial')

    return render(request, 'contas/cadastro.html', {
        'formulario': formulario,
        'next': destino or '',
    })
