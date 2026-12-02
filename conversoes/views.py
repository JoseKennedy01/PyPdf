from django.conf import settings
from django.http import FileResponse
from django.contrib.auth.views import redirect_to_login
from django.shortcuts import render

from contas.retornos import destino_conversor
from .constantes import TIPOS_CONVERSAO_PERMITIDOS
from .excecoes import ErroArquivo
from .forms import FormularioConversao
from .servicos.conversores import converter_pdf_para_png, converter_png_para_pdf


def pagina_inicial(request):
    return render(request, 'inicio.html')


def conversor(request):
    if request.method == 'POST' and not request.user.is_authenticated:
        destino = destino_conversor(request.POST.get('tipo_conversao'))
        return redirect_to_login(destino, settings.LOGIN_URL)

    tipo_retomada = request.GET.get('tipo_conversao')
    retomar = request.GET.get('retomar') == '1'
    tipo_inicial = tipo_retomada if retomar and tipo_retomada in TIPOS_CONVERSAO_PERMITIDOS else None
    inicial = {'tipo_conversao': tipo_inicial} if tipo_inicial else None

    formulario = FormularioConversao(
        request.POST or None,
        request.FILES or None,
        initial=inicial,
    )
    if request.method == 'POST' and formulario.is_valid():
        arquivo = formulario.cleaned_data['arquivo']
        tipo = formulario.cleaned_data['tipo_conversao']
        try:
            if tipo == 'pdf_para_png':
                saida, nome, tipo_resposta = converter_pdf_para_png(arquivo)
            else:
                saida, nome, tipo_resposta = converter_png_para_pdf(arquivo)
        except ErroArquivo as erro:
            formulario.add_error('arquivo', str(erro))
        else:
            return FileResponse(saida, as_attachment=True, filename=nome, content_type=tipo_resposta)

    return render(request, 'conversoes/conversor.html', {'formulario': formulario})
