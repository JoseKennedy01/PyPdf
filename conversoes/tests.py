from io import BytesIO
import zipfile

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase
from PIL import Image
from pypdf import PdfReader

from .excecoes import ErroArquivo
from .forms import FormularioConversao
from .servicos.conversores import (
    converter_jpg_para_pdf,
    converter_pdf_para_jpg,
    converter_pdf_para_png,
    converter_png_para_pdf,
)
from .servicos.organizacao_pdf import processar_arquivos_pdf, proteger_pdf_com_senha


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
        self.assertContains(resposta, 'Converter arquivo')
        self.assertContains(resposta, 'sem cadastro')
        self.assertContains(resposta, 'PDF para JPG')
        self.assertContains(resposta, 'JPG para PDF')

    def test_png_e_convertido_para_pdf(self):
        buffer = BytesIO()
        Image.new('RGB', (24, 24), 'white').save(buffer, format='PNG')
        arquivo = SimpleUploadedFile('imagem.png', buffer.getvalue(), content_type='image/png')

        saida, nome, tipo = converter_png_para_pdf(arquivo)

        self.assertEqual(nome, 'documento.pdf')
        self.assertEqual(tipo, 'application/pdf')
        self.assertTrue(saida.read(5).startswith(b'%PDF-'))
        saida.close()

    def test_jpg_e_convertido_para_pdf(self):
        buffer = BytesIO()
        Image.new('RGB', (24, 24), 'white').save(buffer, format='JPEG')
        arquivo = SimpleUploadedFile('imagem.jpeg', buffer.getvalue(), content_type='image/jpeg')

        saida, nome, tipo = converter_jpg_para_pdf(arquivo)

        self.assertEqual(nome, 'documento.pdf')
        self.assertEqual(tipo, 'application/pdf')
        self.assertEqual(saida.read(5), b'%PDF-')
        saida.close()

    def test_pdf_de_uma_pagina_retorna_png(self):
        arquivo = SimpleUploadedFile('documento.pdf', criar_pdf(), content_type='application/pdf')

        saida, nome, tipo = converter_pdf_para_png(arquivo)

        self.assertEqual(nome, 'pagina.png')
        self.assertEqual(tipo, 'image/png')
        self.assertEqual(saida.read(8), b'\x89PNG\r\n\x1a\n')
        saida.close()

    def test_pdf_de_uma_pagina_retorna_jpg(self):
        arquivo = SimpleUploadedFile('documento.pdf', criar_pdf(), content_type='application/pdf')

        saida, nome, tipo = converter_pdf_para_jpg(arquivo)

        self.assertEqual(nome, 'pagina.jpg')
        self.assertEqual(tipo, 'image/jpeg')
        self.assertEqual(saida.read(3), b'\xff\xd8\xff')
        saida.close()

    def test_visitante_pode_converter_pdf_para_jpg(self):
        arquivo = SimpleUploadedFile('documento.pdf', criar_pdf(), content_type='application/pdf')

        resposta = self.client.post('/conversor/', {
            'tipo_conversao': 'pdf_para_jpg',
            'arquivo': arquivo,
        })

        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta['Content-Type'], 'image/jpeg')
        self.assertIn('pagina.jpg', resposta['Content-Disposition'])

    def test_visitante_pode_converter_jpeg_para_pdf_sem_cadastro(self):
        buffer = BytesIO()
        Image.new('RGB', (24, 24), 'white').save(buffer, format='JPEG')
        arquivo = SimpleUploadedFile('imagem.jpeg', buffer.getvalue(), content_type='image/jpeg')

        resposta = self.client.post('/conversor/', {
            'tipo_conversao': 'jpg_para_pdf',
            'arquivo': arquivo,
        })

        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta['Content-Type'], 'application/pdf')
        self.assertIn('attachment;', resposta['Content-Disposition'])

    def test_pdf_multiplas_paginas_retorna_zip_com_jpgs(self):
        arquivo = SimpleUploadedFile('documento.pdf', criar_pdf(2), content_type='application/pdf')

        saida, nome, tipo = converter_pdf_para_jpg(arquivo)

        with zipfile.ZipFile(saida) as arquivo_zip:
            self.assertEqual(arquivo_zip.namelist(), ['pagina_01.jpg', 'pagina_02.jpg'])
        self.assertEqual(nome, 'paginas_jpg.zip')
        self.assertEqual(tipo, 'application/zip')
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

    def test_operacao_juntar_combina_paginas_sem_perder_pdf(self):
        arquivos = [
            SimpleUploadedFile('um.pdf', criar_pdf(1), content_type='application/pdf'),
            SimpleUploadedFile('dois.pdf', criar_pdf(2), content_type='application/pdf'),
        ]

        saida, nome, tipo = processar_arquivos_pdf('juntar', arquivos)

        self.assertEqual(nome, 'pdfs-juntos.pdf')
        self.assertEqual(tipo, 'application/pdf')
        self.assertEqual(len(PdfReader(saida).pages), 3)
        saida.close()

    def test_operacoes_de_paginas_extrair_excluir_e_reordenar(self):
        arquivo = SimpleUploadedFile('origem.pdf', criar_pdf(3), content_type='application/pdf')

        saida_extraida, _, _ = processar_arquivos_pdf('extrair', [arquivo], '1,3')
        self.assertEqual(len(PdfReader(saida_extraida).pages), 2)
        saida_extraida.close()

        arquivo.seek(0)
        saida_excluida, _, _ = processar_arquivos_pdf('excluir', [arquivo], '2')
        self.assertEqual(len(PdfReader(saida_excluida).pages), 2)
        saida_excluida.close()

        arquivo.seek(0)
        saida_reordenada, nome, _ = processar_arquivos_pdf('reordenar', [arquivo], '3,1,2')
        leitor = PdfReader(saida_reordenada)
        self.assertEqual(len(leitor.pages), 3)
        self.assertEqual(nome, 'paginas-reordenadas.pdf')
        saida_reordenada.close()

    def test_operacao_dividir_retorna_um_pdf_por_pagina_em_zip(self):
        arquivo = SimpleUploadedFile('origem.pdf', criar_pdf(3), content_type='application/pdf')

        saida, nome, tipo = processar_arquivos_pdf('dividir', [arquivo])

        with zipfile.ZipFile(saida) as pacote:
            self.assertEqual(pacote.namelist(), ['pagina_01.pdf', 'pagina_02.pdf', 'pagina_03.pdf'])
            self.assertEqual(len(PdfReader(BytesIO(pacote.read('pagina_01.pdf'))).pages), 1)
        self.assertEqual(nome, 'pdf-dividido.zip')
        self.assertEqual(tipo, 'application/zip')
        saida.close()

    def test_organizacao_recusa_pagina_invalida_e_reordenacao_incompleta(self):
        arquivo = SimpleUploadedFile('origem.pdf', criar_pdf(3), content_type='application/pdf')

        with self.assertRaisesRegex(ErroArquivo, 'números entre 1 e 3'):
            processar_arquivos_pdf('extrair', [arquivo], '4')

        arquivo.seek(0)
        with self.assertRaisesRegex(ErroArquivo, 'cada página uma vez'):
            processar_arquivos_pdf('reordenar', [arquivo], '3,1')

    def test_pagina_de_organizacao_e_publica(self):
        resposta = self.client.get('/organizar-pdf/')

        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, 'Juntar PDFs')
        self.assertContains(resposta, 'Extrair páginas')

    def test_protecao_pdf_requer_senha_e_gera_pdf_criptografado(self):
        arquivo = SimpleUploadedFile('origem.pdf', criar_pdf(), content_type='application/pdf')

        saida, nome, tipo = proteger_pdf_com_senha(arquivo, 'SenhaSegura123!')
        leitor = PdfReader(saida)

        self.assertTrue(leitor.is_encrypted)
        self.assertTrue(leitor.decrypt('SenhaSegura123!'))
        self.assertEqual(nome, 'documento-protegido.pdf')
        self.assertEqual(tipo, 'application/pdf')
        saida.close()

    def test_pagina_proteger_pdf_e_publica_e_confirma_senha(self):
        resposta = self.client.get('/proteger-pdf/')
        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, 'criptografada')

        resposta_senhas_diferentes = self.client.post('/proteger-pdf/', {
            'senha': 'SenhaSegura123!',
            'confirmar_senha': 'OutraSenha123!',
        })
        self.assertEqual(resposta_senhas_diferentes.status_code, 200)
        self.assertContains(resposta_senhas_diferentes, 'As senhas não coincidem.')

    def test_visitante_pode_juntar_pdfs_e_baixar_sem_cadastro(self):
        resposta = self.client.post('/organizar-pdf/', {
            'operacao': 'juntar',
            'arquivos': [
                SimpleUploadedFile('um.pdf', criar_pdf(), content_type='application/pdf'),
                SimpleUploadedFile('dois.pdf', criar_pdf(2), content_type='application/pdf'),
            ],
        })

        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta['Content-Type'], 'application/pdf')
        self.assertIn('pdfs-juntos.pdf', resposta['Content-Disposition'])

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

    def test_visitante_consegue_converter_png_sem_cadastro(self):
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

    def test_visitante_recebe_validacao_do_arquivo_sem_login(self):
        arquivo = SimpleUploadedFile('imagem.png', b'invalido', content_type='image/png')

        resposta = self.client.post('/conversor/', {
            'tipo_conversao': 'png_para_pdf',
            'arquivo': arquivo,
        })

        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, 'imagem', status_code=200)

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
        self.assertEqual(resposta_com_token.status_code, 200)
