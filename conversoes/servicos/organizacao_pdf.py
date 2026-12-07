"""Operações estruturais de PDF que mantêm as páginas vetoriais originais."""

import re
import zipfile
from io import BytesIO
from tempfile import SpooledTemporaryFile

from django.conf import settings
from pypdf import PdfReader, PdfWriter
from pypdf.errors import PdfReadError

from conversoes.excecoes import ErroArquivo


OPERACOES_PDF = {
    'juntar': 'Juntar PDFs',
    'dividir': 'Dividir em arquivos por página',
    'extrair': 'Extrair páginas',
    'excluir': 'Excluir páginas',
    'reordenar': 'Reordenar páginas',
}


def processar_arquivos_pdf(operacao, arquivos, selecao_paginas=''):
    """Junta, extrai, exclui ou reordena páginas com limites do MVP."""
    if operacao not in OPERACOES_PDF:
        raise ErroArquivo('Escolha uma operação de PDF válida.')
    if not arquivos:
        raise ErroArquivo('Selecione pelo menos um arquivo PDF.')
    if len(arquivos) > 10:
        raise ErroArquivo('É possível selecionar até 10 arquivos por operação.')
    if operacao == 'juntar' and len(arquivos) < 2:
        raise ErroArquivo('Selecione pelo menos dois PDFs para juntar.')
    if operacao != 'juntar' and len(arquivos) != 1:
        raise ErroArquivo('Esta operação aceita um PDF por vez.')

    limite_total = getattr(settings, 'LIMITE_TOTAL_BYTES_PDF', 30 * 1024 * 1024)
    if sum(arquivo.size for arquivo in arquivos) > limite_total:
        raise ErroArquivo('O tamanho total dos PDFs ultrapassa 30 MB.')

    leitores = []
    total_paginas = 0
    try:
        for arquivo in arquivos:
            if arquivo.size > settings.LIMITE_BYTES_ARQUIVO:
                raise ErroArquivo('Cada PDF deve ter no máximo 15 MB.')
            cabecalho = arquivo.read(1024)
            arquivo.seek(0)
            if b'%PDF-' not in cabecalho:
                raise ErroArquivo('Um dos arquivos selecionados não parece ser um PDF válido.')
            try:
                leitor = PdfReader(arquivo, strict=False)
                if leitor.is_encrypted:
                    raise ErroArquivo('PDFs protegidos por senha não são aceitos neste momento.')
                quantidade = len(leitor.pages)
            except ErroArquivo:
                raise
            except Exception as erro:
                raise ErroArquivo('Não foi possível abrir um dos PDFs selecionados.') from erro
            if quantidade < 1:
                raise ErroArquivo('Um dos PDFs não contém páginas.')
            total_paginas += quantidade
            leitores.append(leitor)

        if total_paginas > settings.LIMITE_PAGINAS_PDF:
            raise ErroArquivo(
                f'A operação resultaria em {total_paginas} páginas. '
                f'O limite atual é {settings.LIMITE_PAGINAS_PDF} páginas.'
            )

        if operacao == 'dividir':
            return _dividir_em_arquivos(leitores[0])

        escritor = PdfWriter()
        if operacao == 'juntar':
            for leitor in leitores:
                for pagina in leitor.pages:
                    escritor.add_page(pagina)
            nome = 'pdfs-juntos.pdf'
        else:
            paginas = list(leitores[0].pages)
            selecionadas = _interpretar_selecao(selecao_paginas, len(paginas))
            if operacao == 'extrair':
                indices_saida = selecionadas
                nome = 'paginas-extraidas.pdf'
            elif operacao == 'excluir':
                indices_saida = [indice for indice in range(len(paginas)) if indice not in selecionadas]
                if not indices_saida:
                    raise ErroArquivo('A seleção excluiria todas as páginas do PDF.')
                nome = 'paginas-restantes.pdf'
            else:
                if len(selecionadas) != len(paginas) or set(selecionadas) != set(range(len(paginas))):
                    raise ErroArquivo('A nova ordem deve listar cada página uma vez, sem faltar nenhuma.')
                indices_saida = selecionadas
                nome = 'paginas-reordenadas.pdf'

            for indice in indices_saida:
                escritor.add_page(paginas[indice])

        saida = SpooledTemporaryFile(max_size=8 * 1024 * 1024, mode='w+b')
        try:
            escritor.write(saida)
            saida.seek(0, 2)
            limite_saida = getattr(settings, 'LIMITE_BYTES_RESULTADO', 200 * 1024 * 1024)
            if saida.tell() > limite_saida:
                raise ErroArquivo('O resultado ficou grande demais para baixar.')
            saida.seek(0)
            return saida, nome, 'application/pdf'
        except Exception:
            saida.close()
            raise
    except ErroArquivo:
        raise
    except (PdfReadError, OSError, ValueError, KeyError) as erro:
        raise ErroArquivo('Não foi possível processar este PDF.') from erro
    except Exception as erro:
        raise ErroArquivo('Não foi possível concluir a operação com este PDF.') from erro


def _dividir_em_arquivos(leitor):
    saida = SpooledTemporaryFile(max_size=8 * 1024 * 1024, mode='w+b')
    limite_saida = getattr(settings, 'LIMITE_BYTES_RESULTADO', 200 * 1024 * 1024)
    try:
        with zipfile.ZipFile(saida, mode='w', compression=zipfile.ZIP_DEFLATED) as pacote:
            for indice, pagina in enumerate(leitor.pages, start=1):
                escritor_pagina = PdfWriter()
                escritor_pagina.add_page(pagina)
                pdf_individual = BytesIO()
                escritor_pagina.write(pdf_individual)
                if saida.tell() + pdf_individual.tell() > limite_saida:
                    raise ErroArquivo('O resultado ficou grande demais para baixar.')
                pacote.writestr(f'pagina_{indice:02}.pdf', pdf_individual.getvalue())
        saida.seek(0, 2)
        if saida.tell() > limite_saida:
            raise ErroArquivo('O resultado ficou grande demais para baixar.')
        saida.seek(0)
        return saida, 'pdf-dividido.zip', 'application/zip'
    except Exception:
        saida.close()
        raise


def proteger_pdf_com_senha(arquivo, senha):
    """Criptografa um PDF com senha de abertura usando AES-256."""
    if not isinstance(senha, str) or len(senha) < 8 or len(senha) > 128:
        raise ErroArquivo('Use uma senha entre 8 e 128 caracteres.')
    if arquivo.size > settings.LIMITE_BYTES_ARQUIVO:
        raise ErroArquivo('O PDF deve ter no máximo 15 MB.')
    if not (arquivo.name or '').lower().endswith('.pdf'):
        raise ErroArquivo('Selecione um arquivo com extensão .pdf.')
    cabecalho = arquivo.read(1024)
    arquivo.seek(0)
    if b'%PDF-' not in cabecalho:
        raise ErroArquivo('O conteúdo do arquivo não parece ser um PDF válido.')
    try:
        leitor = PdfReader(arquivo, strict=False)
        if leitor.is_encrypted:
            raise ErroArquivo('Este PDF já está protegido por senha. Remova a proteção antes de aplicar outra.')
        if not leitor.pages:
            raise ErroArquivo('O PDF não contém páginas para proteger.')
        if len(leitor.pages) > settings.LIMITE_PAGINAS_PDF:
            raise ErroArquivo(f'O PDF ultrapassa o limite de {settings.LIMITE_PAGINAS_PDF} páginas.')
        escritor = PdfWriter(clone_from=leitor)
        escritor.encrypt(senha, algorithm='AES-256')
        saida = SpooledTemporaryFile(max_size=8 * 1024 * 1024, mode='w+b')
        try:
            escritor.write(saida)
            saida.seek(0, 2)
            if saida.tell() > getattr(settings, 'LIMITE_BYTES_RESULTADO', 200 * 1024 * 1024):
                raise ErroArquivo('O PDF protegido ficou grande demais para baixar.')
            saida.seek(0)
            return saida, 'documento-protegido.pdf', 'application/pdf'
        except Exception:
            saida.close()
            raise
    except ErroArquivo:
        raise
    except Exception as erro:
        raise ErroArquivo('Não foi possível proteger este PDF.') from erro
    finally:
        arquivo.seek(0)


def _interpretar_selecao(texto, total_paginas):
    """Converte uma sequência como 1,3-5 em índices de páginas iniciados em zero."""
    if not isinstance(texto, str) or not texto.strip():
        raise ErroArquivo('Informe as páginas usando números separados por vírgulas, como 1,3-5.')

    indices = []
    for item in texto.split(','):
        item = item.strip()
        correspondencia = re.fullmatch(r'(\d+)(?:\s*-\s*(\d+))?', item)
        if not correspondencia:
            raise ErroArquivo('Use números ou intervalos de páginas, por exemplo 1,3-5.')
        inicio = int(correspondencia.group(1))
        fim = int(correspondencia.group(2) or inicio)
        if inicio < 1 or fim < inicio or fim > total_paginas:
            raise ErroArquivo(f'Informe números entre 1 e {total_paginas}, sem intervalos invertidos.')
        indices.extend(range(inicio - 1, fim))

    if len(set(indices)) != len(indices):
        raise ErroArquivo('Não repita páginas na seleção.')
    return indices
