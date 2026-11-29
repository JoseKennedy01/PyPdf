from django.contrib import messages
from django.contrib.auth import login
from django.shortcuts import redirect, render

from .forms import FormularioCadastro


def cadastro(request):
    if request.user.is_authenticated:
        return redirect('conversoes:pagina_inicial')

    formulario = FormularioCadastro(request.POST or None)
    if request.method == 'POST' and formulario.is_valid():
        usuario = formulario.save()
        login(request, usuario)
        messages.success(request, 'Sua conta foi criada.')
        return redirect('conversoes:pagina_inicial')

    return render(request, 'contas/cadastro.html', {'formulario': formulario})
