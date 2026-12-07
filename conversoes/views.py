import json

from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import redirect_to_login

from django.http import FileResponse, JsonResponse
from django.shortcuts import render

from contas.retornos import destino_conversor
from .constantes import TIPOS_CONVERSAO_PERMITIDOS
from .excecoes import ErroArquivo
from .forms import FormularioConversao
from .servicos.conversores import (
    carregar_blocos_word,
    converter_pdf_para_png,
    converter_pdf_para_word,
    converter_png_para_pdf,
    converter_word_para_pdf,
    criar_word_de_blocos,
)
from .validadores import validar_arquivo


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
            elif tipo == 'png_para_pdf':
                saida, nome, tipo_resposta = converter_png_para_pdf(arquivo)
            elif tipo == 'pdf_para_word':
                saida, nome, tipo_resposta = converter_pdf_para_word(
                    arquivo,
                    formulario.cleaned_data.get('modo_pdf_word', 'preservar_visual'),
                )
            else:
                saida, nome, tipo_resposta = converter_word_para_pdf(arquivo)
        except ErroArquivo as erro:
            formulario.add_error('arquivo', str(erro))
        else:
            return FileResponse(saida, as_attachment=True, filename=nome, content_type=tipo_resposta)

    return render(request, 'conversoes/conversor.html', {'formulario': formulario})


@login_required
def editor_word(request):
    blocos = []
    nome_documento = 'documento.docx'
    erros = []
    if request.method == 'POST':
        arquivo = request.FILES.get('arquivo')
        if not arquivo:
            erros.append('Escolha um arquivo DOCX para começar.')
        else:
            try:
                validar_arquivo(arquivo, 'docx')
                blocos = carregar_blocos_word(arquivo)
                nome_documento = arquivo.name
                if not blocos:
                    erros.append('O documento não contém parágrafos editáveis.')
            except ErroArquivo as erro:
                erros.append(str(erro))
            except Exception:
                erros.append('Não foi possível abrir este documento do Word.')
    return render(request, 'conversoes/editor_word.html', {
        'blocos_editor': blocos,
        'nome_documento': nome_documento,
        'erros_editor': erros,
    })


@login_required
def exportar_word_editado(request):
    if request.method != 'POST':
        return JsonResponse({'erro': 'Método não permitido.'}, status=405)
    if len(request.body) > 2 * 1024 * 1024:
        return JsonResponse({'erro': 'O documento editado ultrapassa o limite de envio.'}, status=413)
    try:
        dados = json.loads(request.body)
        blocos = dados.get('blocos', [])
        if not isinstance(blocos, list) or len(blocos) > 5000:
            return JsonResponse({'erro': 'O documento tem blocos demais para exportar.'}, status=400)
        blocos_validos = []
        for bloco in blocos:
            if not isinstance(bloco, dict) or not isinstance(bloco.get('texto', ''), str):
                continue
            tipo = bloco.get('tipo')
            if tipo not in {'titulo', 'paragrafo', 'lista'}:
                tipo = 'paragrafo'
            bloco_seguro = {'tipo': tipo, 'texto': bloco['texto'][:10000]}
            runs = bloco.get('runs')
            if isinstance(runs, list):
                bloco_seguro['runs'] = [
                    {
                        'texto': run['texto'][:10000],
                        'negrito': bool(run.get('negrito')),
                        'italico': bool(run.get('italico')),
                        'sublinhado': bool(run.get('sublinhado')),
                    }
                    for run in runs[:1000]
                    if isinstance(run, dict) and isinstance(run.get('texto'), str)
                ]
            blocos_validos.append(bloco_seguro)
        saida = criar_word_de_blocos(blocos_validos)
        return FileResponse(
            saida,
            as_attachment=True,
            filename='documento-editado.docx',
            content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document',
        )
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({'erro': 'Não foi possível ler o conteúdo editado.'}, status=400)
    except Exception:
        return JsonResponse({'erro': 'Não foi possível gerar o documento editado.'}, status=400)
