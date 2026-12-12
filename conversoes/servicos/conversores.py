from io import BytesIO
from pathlib import Path
import shutil
import tempfile
import warnings
import zipfile
from tempfile import SpooledTemporaryFile

import pypdfium2 as pdfium
from PIL import Image, UnidentifiedImageError
import pdfplumber
import oxidocs
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches

from django.conf import settings

from conversoes.excecoes import ErroArquivo


def converter_pdf_para_png(arquivo):
    """Renderiza cada página do PDF como PNG; várias páginas viram um ZIP."""
    saida = None
    try:
        with pdfium.PdfDocument(arquivo) as documento:
            revisao_seguranca = pdfium.raw.FPDF_GetSecurityHandlerRevision(documento.raw)
            if revisao_seguranca >= 0:
                raise ErroArquivo('PDFs protegidos por senha não são aceitos neste momento.')

            total_paginas = len(documento)
            if total_paginas < 1:
                raise ErroArquivo('O PDF não contém páginas para converter.')
            if total_paginas > settings.LIMITE_PAGINAS_PDF:
                raise ErroArquivo(
                    f'O PDF tem {total_paginas} páginas. O limite atual é '
                    f'{settings.LIMITE_PAGINAS_PDF} páginas.'
                )

            if total_paginas == 1:
                saida = SpooledTemporaryFile(max_size=8 * 1024 * 1024, mode='w+b')
                _renderizar_pagina(documento, 0, saida)
                _validar_tamanho_saida(saida)
                saida.seek(0)
                return saida, 'pagina.png', 'image/png'

            saida = SpooledTemporaryFile(max_size=8 * 1024 * 1024, mode='w+b')
            tamanho_maximo = getattr(settings, 'LIMITE_BYTES_RESULTADO', 200 * 1024 * 1024)
            with zipfile.ZipFile(saida, mode='w', compression=zipfile.ZIP_DEFLATED) as arquivo_zip:
                for indice in range(total_paginas):
                    imagem = _renderizar_pagina(documento, indice)
                    buffer_imagem = BytesIO()
                    try:
                        imagem.save(buffer_imagem, format='PNG')
                        arquivo_zip.writestr(f'pagina_{indice + 1:02}.png', buffer_imagem.getvalue())
                        if saida.tell() > tamanho_maximo:
                            raise ErroArquivo('O resultado ficou grande demais para baixar. Tente um PDF menor.')
                    finally:
                        imagem.close()
            _validar_tamanho_saida(saida)
            return saida, 'paginas.zip', 'application/zip'
    except ErroArquivo:
        if saida is not None:
            saida.close()
        raise
    except pdfium.PdfiumError as erro:
        if saida is not None:
            saida.close()
        if erro.err_code == pdfium.raw.FPDF_ERR_PASSWORD:
            raise ErroArquivo('PDFs protegidos por senha não são aceitos neste momento.') from erro
        raise ErroArquivo('Não foi possível abrir o PDF. Confira se o arquivo está íntegro.') from erro
    except Exception as erro:
        if saida is not None:
            saida.close()
        raise ErroArquivo('Não foi possível converter o PDF para PNG.') from erro


def converter_pdf_para_jpg(arquivo):
    """Renderiza páginas PDF como JPG; PDFs com várias páginas retornam ZIP."""
    saida = None
    try:
        with pdfium.PdfDocument(arquivo) as documento:
            revisao_seguranca = pdfium.raw.FPDF_GetSecurityHandlerRevision(documento.raw)
            if revisao_seguranca >= 0:
                raise ErroArquivo('PDFs protegidos por senha não são aceitos neste momento.')
            total_paginas = len(documento)
            if total_paginas < 1:
                raise ErroArquivo('O PDF não contém páginas para converter.')
            if total_paginas > settings.LIMITE_PAGINAS_PDF:
                raise ErroArquivo(
                    f'O PDF tem {total_paginas} páginas. O limite atual é '
                    f'{settings.LIMITE_PAGINAS_PDF} páginas.'
                )

            if total_paginas == 1:
                imagem = _renderizar_pagina(documento, 0)
                try:
                    imagem_rgb = imagem.convert('RGB')
                    saida = SpooledTemporaryFile(max_size=8 * 1024 * 1024, mode='w+b')
                    imagem_rgb.save(saida, format='JPEG', quality=90, optimize=True)
                    imagem_rgb.close()
                finally:
                    imagem.close()
                _validar_tamanho_saida(saida)
                return saida, 'pagina.jpg', 'image/jpeg'

            saida = SpooledTemporaryFile(max_size=8 * 1024 * 1024, mode='w+b')
            tamanho_maximo = getattr(settings, 'LIMITE_BYTES_RESULTADO', 200 * 1024 * 1024)
            with zipfile.ZipFile(saida, mode='w', compression=zipfile.ZIP_DEFLATED) as arquivo_zip:
                for indice in range(total_paginas):
                    imagem = _renderizar_pagina(documento, indice)
                    buffer_imagem = BytesIO()
                    try:
                        imagem_rgb = imagem.convert('RGB')
                        imagem_rgb.save(buffer_imagem, format='JPEG', quality=90, optimize=True)
                        imagem_rgb.close()
                        arquivo_zip.writestr(f'pagina_{indice + 1:02}.jpg', buffer_imagem.getvalue())
                        if saida.tell() > tamanho_maximo:
                            raise ErroArquivo('O resultado ficou grande demais para baixar. Tente um PDF menor.')
                    finally:
                        imagem.close()
            _validar_tamanho_saida(saida)
            return saida, 'paginas_jpg.zip', 'application/zip'
    except ErroArquivo:
        if saida is not None:
            saida.close()
        raise
    except pdfium.PdfiumError as erro:
        if saida is not None:
            saida.close()
        if erro.err_code == pdfium.raw.FPDF_ERR_PASSWORD:
            raise ErroArquivo('PDFs protegidos por senha não são aceitos neste momento.') from erro
        raise ErroArquivo('Não foi possível abrir o PDF. Confira se o arquivo está íntegro.') from erro
    except Exception as erro:
        if saida is not None:
            saida.close()
        raise ErroArquivo('Não foi possível converter o PDF para JPG.') from erro


def _renderizar_pagina(documento, indice, destino=None):
    largura_pdf, altura_pdf = documento.get_page_size(indice)
    escala = settings.RESOLUCAO_PDF_PNG / 72
    largura_pixels = round(largura_pdf * escala)
    altura_pixels = round(altura_pdf * escala)
    if (
        largura_pixels < 1
        or altura_pixels < 1
        or largura_pixels * altura_pixels > settings.LIMITE_PIXELS_POR_PAGINA
    ):
        raise ErroArquivo('Uma página do PDF tem dimensões grandes demais para converter.')

    pagina = documento[indice]
    try:
        bitmap = pagina.render(scale=escala)
        try:
            imagem = bitmap.to_pil().copy()
        finally:
            bitmap.close()
        if destino is not None:
            imagem.save(destino, format='PNG')
            imagem.close()
            return None
        return imagem
    finally:
        pagina.close()


def converter_png_para_pdf(arquivo):
    """Converte a imagem PNG recebida em um PDF de uma página."""
    try:
        with warnings.catch_warnings():
            warnings.simplefilter('error', Image.DecompressionBombWarning)
            with Image.open(arquivo) as imagem_original:
                if imagem_original.format != 'PNG':
                    raise ErroArquivo('O conteúdo do arquivo não é um PNG.')
                imagem = imagem_original.convert('RGB')
        saida = SpooledTemporaryFile(max_size=8 * 1024 * 1024, mode='w+b')
        try:
            imagem.save(saida, format='PDF', resolution=settings.RESOLUCAO_PDF_PNG)
            _validar_tamanho_saida(saida)
        except Exception:
            saida.close()
            raise
        finally:
            imagem.close()
        saida.seek(0)
        return saida, 'documento.pdf', 'application/pdf'
    except ErroArquivo:
        raise
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError,
            Image.DecompressionBombWarning) as erro:
        raise ErroArquivo('Não foi possível converter esta imagem PNG.') from erro


def converter_jpg_para_pdf(arquivo):
    """Converte uma imagem JPG válida em um PDF de uma página."""
    try:
        with warnings.catch_warnings():
            warnings.simplefilter('error', Image.DecompressionBombWarning)
            with Image.open(arquivo) as imagem_original:
                if imagem_original.format != 'JPEG':
                    raise ErroArquivo('O conteúdo do arquivo não é uma imagem JPG.')
                imagem = imagem_original.convert('RGB')
        saida = SpooledTemporaryFile(max_size=8 * 1024 * 1024, mode='w+b')
        try:
            imagem.save(saida, format='PDF', resolution=settings.RESOLUCAO_PDF_PNG)
            _validar_tamanho_saida(saida)
        except Exception:
            saida.close()
            raise
        finally:
            imagem.close()
        saida.seek(0)
        return saida, 'documento.pdf', 'application/pdf'
    except ErroArquivo:
        raise
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError,
            Image.DecompressionBombWarning) as erro:
        raise ErroArquivo('Não foi possível converter esta imagem JPG.') from erro


def _validar_tamanho_saida(saida):
    saida.seek(0, 2)
    if saida.tell() > getattr(settings, 'LIMITE_BYTES_RESULTADO', 200 * 1024 * 1024):
        raise ErroArquivo('O resultado ficou grande demais para baixar. Tente um arquivo menor.')
    saida.seek(0)


def converter_pdf_para_word(arquivo, modo='preservar_visual'):
    """Converte para DOCX preservando o visual ou extraindo texto editável."""
    if modo == 'texto_editavel':
        return _converter_pdf_para_word_texto(arquivo)
    return _converter_pdf_para_word_visual(arquivo)


def _converter_pdf_para_word_visual(arquivo):
    """Coloca uma renderização de cada página em uma página DOCX do mesmo tamanho."""
    saida = SpooledTemporaryFile(max_size=8 * 1024 * 1024, mode='w+b')
    try:
        documento = Document()
        with pdfium.PdfDocument(arquivo) as pdf:
            revisao_seguranca = pdfium.raw.FPDF_GetSecurityHandlerRevision(pdf.raw)
            if revisao_seguranca >= 0:
                raise ErroArquivo('PDFs protegidos por senha não são aceitos neste momento.')
            if not len(pdf):
                raise ErroArquivo('O PDF não contém páginas para converter.')
            if len(pdf) > settings.LIMITE_PAGINAS_PDF:
                raise ErroArquivo(f'O PDF ultrapassa o limite de {settings.LIMITE_PAGINAS_PDF} páginas.')
            largura_docx_pt, altura_docx_pt = pdf.get_page_size(0)
            if largura_docx_pt > 22 * 72 or altura_docx_pt > 22 * 72:
                raise ErroArquivo('Uma página do PDF tem dimensões que o Word não suporta.')
            _configurar_secao_pagina(documento.sections[0], largura_docx_pt, altura_docx_pt)
            for indice in range(len(pdf)):
                largura_pt, altura_pt = pdf.get_page_size(indice)
                if largura_pt <= 0 or altura_pt <= 0 or largura_pt > 22 * 72 or altura_pt > 22 * 72:
                    raise ErroArquivo('Uma página do PDF tem dimensões que o Word não suporta.')

                area_pontos = largura_pt * altura_pt
                escala = min(300 / 72, (settings.LIMITE_PIXELS_POR_PAGINA / area_pontos) ** 0.5)
                pagina = pdf[indice]
                try:
                    bitmap = pagina.render(scale=escala)
                    try:
                        imagem = bitmap.to_pil().copy()
                    finally:
                        bitmap.close()
                finally:
                    pagina.close()

                buffer_imagem = BytesIO()
                try:
                    imagem.save(buffer_imagem, format='PNG', optimize=True)
                finally:
                    imagem.close()
                buffer_imagem.seek(0)
                paragrafo = documento.add_paragraph()
                if indice:
                    paragrafo.paragraph_format.page_break_before = True
                paragrafo.alignment = WD_ALIGN_PARAGRAPH.CENTER
                paragrafo.paragraph_format.space_before = 0
                paragrafo.paragraph_format.space_after = 0
                paragrafo.paragraph_format.left_indent = 0
                paragrafo.paragraph_format.right_indent = 0
                fator_encaixe = min(largura_docx_pt / largura_pt, altura_docx_pt / altura_pt)
                largura_imagem_pt = largura_pt * fator_encaixe
                altura_imagem_pt = altura_pt * fator_encaixe
                paragrafo.paragraph_format.space_before = Inches(
                    max(0, altura_docx_pt - altura_imagem_pt) / 144
                )
                paragrafo.add_run().add_picture(
                    buffer_imagem,
                    width=Inches(largura_imagem_pt / 72),
                    height=Inches(altura_imagem_pt / 72),
                )
                buffer_imagem.close()
        documento.save(saida)
        saida.seek(0, 2)
        if saida.tell() > getattr(settings, 'LIMITE_BYTES_RESULTADO', 200 * 1024 * 1024):
            raise ErroArquivo('O DOCX resultante ficou grande demais para baixar. Tente um PDF menor.')
        saida.seek(0)
        return saida, 'documento.docx', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
    except ErroArquivo:
        saida.close()
        raise
    except pdfium.PdfiumError as erro:
        saida.close()
        if erro.err_code == pdfium.raw.FPDF_ERR_PASSWORD:
            raise ErroArquivo('PDFs protegidos por senha não são aceitos neste momento.') from erro
        raise ErroArquivo('Não foi possível abrir o PDF para preservar suas páginas.') from erro
    except Exception as erro:
        saida.close()
        raise ErroArquivo('Não foi possível montar o DOCX com as páginas do PDF.') from erro
    finally:
        arquivo.seek(0)


def _configurar_secao_pagina(secao, largura_pt, altura_pt):
    secao.page_width = Inches(largura_pt / 72)
    secao.page_height = Inches(altura_pt / 72)
    secao.top_margin = Inches(0)
    secao.bottom_margin = Inches(0)
    secao.left_margin = Inches(0)
    secao.right_margin = Inches(0)
    secao.gutter = Inches(0)
    secao.header_distance = Inches(0)
    secao.footer_distance = Inches(0)


def _converter_pdf_para_word_texto(arquivo):
    """Extrai texto selecionável para DOCX; este modo não mantém o layout original."""
    saida = SpooledTemporaryFile(max_size=8 * 1024 * 1024, mode='w+b')
    try:
        documento = Document()
        texto_encontrado = False
        with pdfplumber.open(arquivo) as pdf:
            if not pdf.pages:
                raise ErroArquivo('O PDF não contém páginas para converter.')
            if len(pdf.pages) > settings.LIMITE_PAGINAS_PDF:
                raise ErroArquivo(f'O PDF ultrapassa o limite de {settings.LIMITE_PAGINAS_PDF} páginas.')
            for indice, pagina in enumerate(pdf.pages):
                texto = pagina.extract_text() or ''
                linhas = [linha.strip() for linha in texto.splitlines() if linha.strip()]
                if linhas:
                    texto_encontrado = True
                    for linha in linhas:
                        documento.add_paragraph(linha)
                if indice < len(pdf.pages) - 1:
                    documento.add_page_break()
        if not texto_encontrado:
            raise ErroArquivo('Este PDF não tem texto selecionável. PDFs escaneados precisam de OCR, que ainda não está disponível.')
        documento.save(saida)
        _validar_tamanho_saida(saida)
        saida.seek(0)
        return saida, 'documento.docx', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
    except ErroArquivo:
        saida.close()
        raise
    except Exception as erro:
        saida.close()
        raise ErroArquivo('Não foi possível extrair o texto deste PDF.') from erro
    finally:
        arquivo.seek(0)


def converter_word_para_pdf(arquivo):
    """Usa o renderizador DOCX no ambiente Python; recusa elementos não suportados."""
    saida = SpooledTemporaryFile(max_size=8 * 1024 * 1024, mode='w+b')
    try:
        with tempfile.TemporaryDirectory(prefix='pypdf-word-pdf-') as pasta:
            origem = Path(pasta, 'documento.docx')
            destino = Path(pasta, 'documento.pdf')
            arquivo.seek(0)
            with origem.open('wb') as arquivo_temporario:
                shutil.copyfileobj(arquivo, arquivo_temporario)
            try:
                oxidocs.docx_to_pdf(
                    str(origem),
                    str(destino),
                    strict=True,
                    timeout=getattr(settings, 'OXIDOCS_TIMEOUT', 120),
                )
            except oxidocs.UnsupportedContent as erro:
                elementos = ', '.join(erro.kinds)
                raise ErroArquivo(
                    f'Este documento usa elementos que o conversor ainda não consegue preservar: {elementos}. '
                    'O PDF não foi gerado para evitar perder conteúdo.'
                ) from erro
            except oxidocs.ConversionError as erro:
                raise ErroArquivo('Não foi possível renderizar este documento Word.') from erro
            if destino.stat().st_size > getattr(settings, 'LIMITE_BYTES_RESULTADO', 200 * 1024 * 1024):
                raise ErroArquivo('O PDF resultante ficou grande demais para baixar. Tente um documento menor.')
            with destino.open('rb') as pdf_convertido:
                if pdf_convertido.read(5) != b'%PDF-':
                    raise ErroArquivo('O renderizador não produziu um PDF válido.')
                pdf_convertido.seek(0)
                shutil.copyfileobj(pdf_convertido, saida)
        saida.seek(0)
        return saida, 'documento.pdf', 'application/pdf'
    except ErroArquivo:
        saida.close()
        raise
    except Exception as erro:
        saida.close()
        raise ErroArquivo('Não foi possível gerar o PDF deste documento Word.') from erro
    finally:
        arquivo.seek(0)


def carregar_blocos_word(arquivo):
    """Lê títulos e parágrafos para o editor simples do navegador."""
    documento = Document(arquivo)
    blocos = []
    for item in documento.iter_inner_content():
        if hasattr(item, 'text'):
            texto = item.text.strip()
            if texto:
                nome = (getattr(getattr(item, 'style', None), 'name', '') or '').lower()
                tipo = 'titulo' if nome.startswith(('heading', 'título')) else 'paragrafo'
                runs = [
                    {'texto': run.text, 'negrito': bool(run.bold), 'italico': bool(run.italic), 'sublinhado': bool(run.underline)}
                    for run in item.runs if run.text
                ]
                blocos.append({'tipo': tipo, 'texto': texto, 'runs': runs})
        else:
            for linha in item.rows:
                blocos.append({'tipo': 'paragrafo', 'texto': ' | '.join(celula.text.strip() for celula in linha.cells)})
    return blocos


def criar_word_de_blocos(blocos):
    """Gera DOCX a partir de blocos editáveis, aceitando apenas texto e estilos simples."""
    saida = SpooledTemporaryFile(max_size=8 * 1024 * 1024, mode='w+b')
    documento = Document()
    for bloco in blocos:
        texto = str(bloco.get('texto', ''))[:10000]
        tipo = bloco.get('tipo')
        if tipo == 'titulo':
            paragrafo = documento.add_heading('', level=1)
        elif tipo == 'lista':
            paragrafo = documento.add_paragraph(style='List Bullet')
        else:
            paragrafo = documento.add_paragraph()
        runs = bloco.get('runs')
        if isinstance(runs, list) and runs:
            for conteudo in runs:
                if not isinstance(conteudo, dict) or not isinstance(conteudo.get('texto'), str):
                    continue
                run = paragrafo.add_run(conteudo['texto'][:10000])
                run.bold = bool(conteudo.get('negrito'))
                run.italic = bool(conteudo.get('italico'))
                run.underline = bool(conteudo.get('sublinhado'))
        else:
            paragrafo.add_run(texto)
    documento.save(saida)
    saida.seek(0)
    return saida
