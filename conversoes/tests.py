from io import BytesIO
import zipfile

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from PIL import Image

from .excecoes import ErroArquivo
from .forms import FormularioConversao
from .servicos.conversores import converter_pdf_para_png, converter_png_para_pdf


def criar_pdf(quantidade_paginas=1):
    paginas = [Image.new('RGB', (24, 24), 'white') for _ in range(quantidade_paginas)]
    buffer = BytesIO()
    paginas[0].save(
        buffer,
        format='PDF',
        save_all=True,
        append_images=paginas[1:],
    )
    for pagina in paginas:
        pagina.close()
    return buffer.getvalue()


class TestesConversoes(TestCase):
    def test_png_e_convertido_para_pdf(self):
        buffer = BytesIO()
        Image.new('RGB', (24, 24), 'white').save(buffer, format='PNG')
        arquivo = SimpleUploadedFile('imagem.png', buffer.getvalue(), content_type='image/png')

        saida, nome, tipo = converter_png_para_pdf(arquivo)

        self.assertEqual(nome, 'documento.pdf')
        self.assertEqual(tipo, 'application/pdf')
        self.assertTrue(saida.read(5).startswith(b'%PDF-'))
        saida.close()

    def test_pdf_de_uma_pagina_retorna_png(self):
        arquivo = SimpleUploadedFile('documento.pdf', criar_pdf(), content_type='application/pdf')

        saida, nome, tipo = converter_pdf_para_png(arquivo)

        self.assertEqual(nome, 'pagina.png')
        self.assertEqual(tipo, 'image/png')
        self.assertEqual(saida.read(8), b'\x89PNG\r\n\x1a\n')
        saida.close()

    def test_pdf_multiplas_paginas_retorna_zip_com_uma_imagem_por_pagina(self):
        arquivo = SimpleUploadedFile('documento.pdf', criar_pdf(2), content_type='application/pdf')

        saida, nome, tipo = converter_pdf_para_png(arquivo)

        with zipfile.ZipFile(saida) as arquivo_zip:
            self.assertEqual(arquivo_zip.namelist(), ['pagina_01.png', 'pagina_02.png'])
        self.assertEqual(nome, 'paginas.zip')
        self.assertEqual(tipo, 'application/zip')
        saida.close()

    def test_pdf_acima_de_15_paginas_e_recusado(self):
        arquivo = SimpleUploadedFile('documento.pdf', criar_pdf(16), content_type='application/pdf')

        with self.assertRaisesRegex(ErroArquivo, 'limite atual é 15'):
            converter_pdf_para_png(arquivo)

    def test_formulario_recusa_extensao_incorreta(self):
        arquivo = SimpleUploadedFile('imagem.jpg', b'conteudo', content_type='image/jpeg')
        formulario = FormularioConversao(
            data={'tipo_conversao': 'png_para_pdf'},
            files={'arquivo': arquivo},
        )

        self.assertFalse(formulario.is_valid())
        self.assertIn('arquivo', formulario.errors)
