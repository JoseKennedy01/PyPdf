from io import BytesIO
import zipfile
from urllib.parse import parse_qs, urlsplit
from unittest.mock import patch

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase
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
    def test_pagina_inicial_publica_apresenta_preparo_da_conversao(self):
        resposta = self.client.get('/')

        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, 'id="formulario-conversao"')
        self.assertContains(resposta, 'data-autenticado="false"')
        self.assertContains(resposta, 'data-url-login="/contas/entrar/"')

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

    def test_visitante_pode_abrir_conversor_e_preservar_tipo_valido(self):
        resposta = self.client.get(
            '/conversor/',
            {'tipo_conversao': 'png_para_pdf', 'retomar': '1'},
        )

        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(
            resposta.context['formulario']['tipo_conversao'].value(),
            'png_para_pdf',
        )

    def test_visitante_nao_preserva_tipo_invalido_ou_sem_retomada(self):
        resposta_tipo_invalido = self.client.get(
            '/conversor/',
            {'tipo_conversao': 'executar_qualquer_coisa', 'retomar': '1'},
        )
        resposta_sem_retomada = self.client.get(
            '/conversor/',
            {'tipo_conversao': 'pdf_para_png'},
        )

        self.assertEqual(resposta_tipo_invalido.context['formulario']['tipo_conversao'].value(), None)
        self.assertEqual(resposta_sem_retomada.context['formulario']['tipo_conversao'].value(), None)

    @patch('conversoes.views.converter_pdf_para_png')
    def test_post_anonimo_nao_chama_servico_e_redireciona_com_tipo_valido(self, converter):
        arquivo = SimpleUploadedFile('documento.pdf', b'%PDF-fake')
        resposta = self.client.post('/conversor/', {
            'tipo_conversao': 'pdf_para_png',
            'arquivo': arquivo,
        })

        converter.assert_not_called()
        self.assertEqual(resposta.status_code, 302)
        self.assertNotIn('arquivo', self.client.session)
        destino_login = urlsplit(resposta['Location'])
        destino = parse_qs(destino_login.query)['next'][0]
        self.assertEqual(destino, '/conversor/?tipo_conversao=pdf_para_png&retomar=1')

    def test_post_anonimo_descarta_tipo_invalido(self):
        resposta = self.client.post('/conversor/', {
            'tipo_conversao': 'externo',
        })

        destino = parse_qs(urlsplit(resposta['Location']).query)['next'][0]
        self.assertEqual(destino, '/conversor/')

    def test_post_autenticado_continua_convertendo(self):
        from contas.models import Usuario

        usuario = Usuario.objects.create_user(
            email='pessoa@exemplo.com',
            nome='Pessoa PyPdf',
            password='SenhaPyPdf!12345',
        )
        self.client.force_login(usuario)
        buffer = BytesIO()
        Image.new('RGB', (24, 24), 'white').save(buffer, format='PNG')
        arquivo = SimpleUploadedFile('imagem.png', buffer.getvalue(), content_type='image/png')

        resposta = self.client.post('/conversor/', {
            'tipo_conversao': 'png_para_pdf',
            'arquivo': arquivo,
        })

        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta['Content-Type'], 'application/pdf')
        self.assertIn('attachment;', resposta['Content-Disposition'])

    def test_csrf_continua_obrigatorio_para_post_anonimo(self):
        cliente_com_csrf = Client(enforce_csrf_checks=True)
        resposta_sem_token = cliente_com_csrf.post('/conversor/', {
            'tipo_conversao': 'pdf_para_png',
        })

        self.assertEqual(resposta_sem_token.status_code, 403)
        cliente_com_csrf.get('/conversor/')
        token = cliente_com_csrf.cookies['csrftoken'].value
        resposta_com_token = cliente_com_csrf.post(
            '/conversor/',
            {'tipo_conversao': 'pdf_para_png'},
            HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(resposta_com_token.status_code, 302)
