from io import BytesIO
import warnings
import zipfile
from tempfile import SpooledTemporaryFile

import pypdfium2 as pdfium
from PIL import Image, UnidentifiedImageError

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
                saida.seek(0)
                return saida, 'pagina.png', 'image/png'

            saida = SpooledTemporaryFile(max_size=8 * 1024 * 1024, mode='w+b')
            with zipfile.ZipFile(saida, mode='w', compression=zipfile.ZIP_DEFLATED) as arquivo_zip:
                for indice in range(total_paginas):
                    imagem = _renderizar_pagina(documento, indice)
                    buffer_imagem = BytesIO()
                    try:
                        imagem.save(buffer_imagem, format='PNG')
                        arquivo_zip.writestr(f'pagina_{indice + 1:02}.png', buffer_imagem.getvalue())
                    finally:
                        imagem.close()
            saida.seek(0)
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
