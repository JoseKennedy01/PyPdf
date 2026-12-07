import warnings
import zipfile

from django.conf import settings
from PIL import Image, UnidentifiedImageError

from .excecoes import ErroArquivo


def validar_arquivo(arquivo, tipo_esperado):
    """Confere tamanho, extensão e assinatura/conteúdo antes da conversão."""
    limite = settings.LIMITE_BYTES_ARQUIVO
    if arquivo.size > limite:
        raise ErroArquivo('O arquivo ultrapassa o limite de 15 MB.')

    nome = arquivo.name or ''
    extensao = nome.rsplit('.', 1)[-1].lower() if '.' in nome else ''
    if tipo_esperado == 'pdf':
        if extensao != 'pdf':
            raise ErroArquivo('Selecione um arquivo com extensão .pdf.')
        cabecalho = arquivo.read(1024)
        arquivo.seek(0)
        if b'%PDF-' not in cabecalho:
            raise ErroArquivo('O conteúdo do arquivo não parece ser um PDF válido.')
        return

    if tipo_esperado == 'png':
        if extensao != 'png':
            raise ErroArquivo('Selecione um arquivo com extensão .png.')
        try:
            with warnings.catch_warnings():
                warnings.simplefilter('error', Image.DecompressionBombWarning)
                with Image.open(arquivo) as imagem:
                    if imagem.format != 'PNG':
                        raise ErroArquivo('O conteúdo do arquivo não é um PNG.')
                    if imagem.width * imagem.height > settings.LIMITE_PIXELS_POR_PAGINA:
                        raise ErroArquivo('A imagem PNG tem dimensões grandes demais para processar.')
                    imagem.verify()
        except (UnidentifiedImageError, OSError, Image.DecompressionBombError,
                Image.DecompressionBombWarning) as erro:
            raise ErroArquivo('A imagem PNG está inválida ou é grande demais para processar.') from erro
        finally:
            arquivo.seek(0)
        return

    if tipo_esperado == 'jpg':
        if extensao not in {'jpg', 'jpeg'}:
            raise ErroArquivo('Selecione uma imagem com extensão .jpg ou .jpeg.')
        try:
            with warnings.catch_warnings():
                warnings.simplefilter('error', Image.DecompressionBombWarning)
                with Image.open(arquivo) as imagem:
                    if imagem.format != 'JPEG':
                        raise ErroArquivo('O conteúdo do arquivo não é uma imagem JPG.')
                    if imagem.width * imagem.height > settings.LIMITE_PIXELS_POR_PAGINA:
                        raise ErroArquivo('A imagem JPG tem dimensões grandes demais para processar.')
                    imagem.verify()
        except (UnidentifiedImageError, OSError, Image.DecompressionBombError,
                Image.DecompressionBombWarning) as erro:
            raise ErroArquivo('A imagem JPG está inválida ou é grande demais para processar.') from erro
        finally:
            arquivo.seek(0)
        return

    if tipo_esperado == 'docx':
        if extensao != 'docx':
            raise ErroArquivo('Selecione um documento do Word com extensão .docx.')
        try:
            with zipfile.ZipFile(arquivo) as pacote:
                membros = pacote.infolist()
                tamanho_descompactado = sum(membro.file_size for membro in membros)
                if (len(membros) > 5000 or tamanho_descompactado > 100 * 1024 * 1024
                        or 'word/document.xml' not in pacote.namelist() or pacote.testzip() is not None):
                    raise ErroArquivo('O documento do Word está incompleto ou inválido.')
        except ErroArquivo:
            raise
        except (zipfile.BadZipFile, OSError, NotImplementedError, RuntimeError) as erro:
            raise ErroArquivo('O documento do Word está inválido.') from erro
        finally:
            arquivo.seek(0)
        return

    raise ErroArquivo('Tipo de conversão não reconhecido.')
