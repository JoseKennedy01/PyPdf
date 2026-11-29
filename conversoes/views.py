from django.contrib.auth.decorators import login_required
from django.http import FileResponse
from django.shortcuts import render

from .excecoes import ErroArquivo
from .forms import FormularioConversao
from .servicos.conversores import converter_pdf_para_png, converter_png_para_pdf


def pagina_inicial(request):
    return render(request, 'inicio.html')


@login_required
def conversor(request):
    formulario = FormularioConversao(request.POST or None, request.FILES or None)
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
