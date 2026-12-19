from io import BytesIO
import json
from tempfile import SpooledTemporaryFile
from unittest.mock import patch
import zipfile

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase, override_settings
from PIL import Image
from docx import Document
from pypdf import PdfReader, PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

from .excecoes import ErroArquivo
from .forms import FormularioConversao
from .forms_organizacao import FormularioProtecaoPDF
from .servicos.conversores import (
    converter_jpg_para_pdf,
    converter_pdf_para_jpg,
    converter_pdf_para_png,
    converter_pdf_para_word,
    converter_png_para_pdf,
    converter_word_para_pdf,
)
from .servicos.organizacao_pdf import processar_arquivos_pdf, proteger_pdf_com_senha
from .validadores import validar_arquivo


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


def criar_pdf_com_texto(textos_por_pagina):
    """Gera PDF de teste com texto ASCII selecionável e páginas opcionais vazias."""
    escritor = PdfWriter()
    for texto in textos_por_pagina:
        pagina = escritor.add_blank_page(width=300, height=300)
        if texto:
            pagina[NameObject("/Resources")] = DictionaryObject({
                NameObject("/Font"): DictionaryObject({
                    NameObject("/F1"): DictionaryObject({
                        NameObject("/Type"): NameObject("/Font"),
                        NameObject("/Subtype"): NameObject("/Type1"),
                        NameObject("/BaseFont"): NameObject("/Helvetica"),
                    }),
                }),
            })
            texto_pdf = texto.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
            fluxo = DecodedStreamObject()
            fluxo.set_data(f"BT /F1 12 Tf 20 250 Td ({texto_pdf}) Tj ET".encode("ascii"))
            pagina[NameObject("/Contents")] = escritor._add_object(fluxo)
    buffer = BytesIO()
    escritor.write(buffer)
    return buffer.getvalue()


def criar_docx():
    documento = Document()
    documento.add_paragraph('Documento de teste')
    buffer = BytesIO()
    documento.save(buffer)
    return buffer.getvalue()


class TestesConversoes(TestCase):
    def test_pagina_inicial_publica_apresenta_preparo_da_conversao(self):
        resposta = self.client.get('/')

        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, 'id="formulario-conversao"')
        self.assertContains(resposta, 'Converter arquivo')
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

    @override_settings(LIMITE_BYTES_RESULTADO=1)
    def test_pdf_para_png_recusa_resultado_acima_do_limite(self):
        arquivo = SimpleUploadedFile('documento.pdf', criar_pdf(), content_type='application/pdf')

        with self.assertRaisesRegex(ErroArquivo, 'resultado ficou grande demais'):
            converter_pdf_para_png(arquivo)

    @override_settings(LIMITE_BYTES_RESULTADO=1)
    def test_png_para_pdf_recusa_saida_acima_do_limite(self):
        buffer = BytesIO()
        Image.new('RGB', (24, 24), 'white').save(buffer, format='PNG')
        arquivo = SimpleUploadedFile('imagem.png', buffer.getvalue(), content_type='image/png')

        with self.assertRaisesRegex(ErroArquivo, 'resultado ficou grande demais'):
            converter_png_para_pdf(arquivo)

    def test_limite_exato_de_15_mib_e_aceito_e_um_byte_acima_e_recusado(self):
        limite = 15 * 1024 * 1024
        no_limite = SimpleUploadedFile('limite.pdf', b'%PDF-' + b'0' * (limite - 5))
        acima = SimpleUploadedFile('acima.pdf', b'%PDF-' + b'0' * limite)

        validar_arquivo(no_limite, 'pdf')
        with self.assertRaisesRegex(ErroArquivo, '15 MB'):
            validar_arquivo(acima, 'pdf')

    def test_pdf_corrompido_retorna_erro_seguro(self):
        arquivo = SimpleUploadedFile('corrompido.pdf', b'%PDF-nao-e-um-documento-valido')

        with self.assertRaisesRegex(ErroArquivo, 'Não foi possível abrir o PDF'):
            converter_pdf_para_png(arquivo)

    def test_pdf_protegido_e_recusado_nos_fluxos_de_conversao_e_organizacao(self):
        escritor = PdfWriter()
        escritor.add_blank_page(width=100, height=100)
        escritor.encrypt('senha-teste')
        buffer = BytesIO()
        escritor.write(buffer)
        dados = buffer.getvalue()

        arquivo_conversao = SimpleUploadedFile('protegido.pdf', dados)
        with self.assertRaisesRegex(ErroArquivo, 'protegidos por senha'):
            converter_pdf_para_png(arquivo_conversao)

        arquivo_organizacao = SimpleUploadedFile('protegido.pdf', dados)
        with self.assertRaisesRegex(ErroArquivo, 'protegidos por senha'):
            processar_arquivos_pdf('dividir', [arquivo_organizacao])

    def test_pdf_para_docx_visual_produz_documento_valido(self):
        arquivo = SimpleUploadedFile('documento.pdf', criar_pdf(), content_type='application/pdf')

        saida, nome, tipo = converter_pdf_para_word(arquivo)

        self.assertEqual(nome, 'documento.docx')
        self.assertEqual(tipo, 'application/vnd.openxmlformats-officedocument.wordprocessingml.document')
        self.assertIsNotNone(Document(saida))
        saida.close()

    def test_pdf_para_docx_texto_preserva_texto_selecionavel_e_pagina_vazia(self):
        arquivo = SimpleUploadedFile(
            'texto.pdf',
            criar_pdf_com_texto(['PyPdf (texto) - teste #8!', '', 'Terceira pagina']),
            content_type='application/pdf',
        )

        saida, _, _ = converter_pdf_para_word(arquivo, modo='texto_editavel')
        documento = Document(saida)
        textos = [paragrafo.text for paragrafo in documento.paragraphs]

        self.assertIn('PyPdf (texto) - teste #8!', textos)
        self.assertIn('Terceira pagina', textos)
        quebras = sum(
            1 for paragrafo in documento.paragraphs
            for quebra in paragrafo._p.xpath('.//w:br[@w:type="page"]')
        )
        self.assertEqual(quebras, 2)
        saida.close()

    def test_pdf_para_docx_texto_recusa_pdf_sem_texto_selecionavel(self):
        arquivo = SimpleUploadedFile('vazio.pdf', criar_pdf(1), content_type='application/pdf')

        with self.assertRaisesRegex(ErroArquivo, 'não tem texto selecionável'):
            converter_pdf_para_word(arquivo, modo='texto_editavel')

    def test_docx_para_pdf_produz_pdf_valido(self):
        documento = Document()
        documento.add_paragraph('Teste de conversão PyPdf')
        buffer = BytesIO()
        documento.save(buffer)
        arquivo = SimpleUploadedFile('documento.docx', buffer.getvalue(), content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document')

        saida, nome, tipo = converter_word_para_pdf(arquivo)

        self.assertEqual(nome, 'documento.pdf')
        self.assertEqual(tipo, 'application/pdf')
        self.assertTrue(PdfReader(saida).pages)
        saida.close()

    def test_pdf_com_15_paginas_e_aceito(self):
        arquivo = SimpleUploadedFile('documento.pdf', criar_pdf(15), content_type='application/pdf')

        saida, _, _ = converter_pdf_para_png(arquivo)

        with zipfile.ZipFile(saida) as pacote:
            self.assertEqual(len(pacote.namelist()), 15)
        saida.close()

    def test_pdf_de_uma_pagina_retorna_jpg(self):
        arquivo = SimpleUploadedFile('documento.pdf', criar_pdf(), content_type='application/pdf')

        saida, nome, tipo = converter_pdf_para_jpg(arquivo)

        self.assertEqual(nome, 'pagina.jpg')
        self.assertEqual(tipo, 'image/jpeg')
        self.assertEqual(saida.read(3), b'\xff\xd8\xff')
        saida.close()

    def test_visitante_nao_pode_converter_pdf_para_jpg(self):
        arquivo = SimpleUploadedFile('documento.pdf', criar_pdf(), content_type='application/pdf')

        resposta = self.client.post('/conversor/', {
            'tipo_conversao': 'pdf_para_jpg',
            'arquivo': arquivo,
        })

        self.assertEqual(resposta.status_code, 302)
        self.assertIn('/contas/entrar/', resposta.url)
        self.assertIn('next=/conversor/', resposta.url)

    def test_visitante_nao_pode_converter_jpeg_para_pdf(self):
        buffer = BytesIO()
        Image.new('RGB', (24, 24), 'white').save(buffer, format='JPEG')
        arquivo = SimpleUploadedFile('imagem.jpeg', buffer.getvalue(), content_type='image/jpeg')

        resposta = self.client.post('/conversor/', {
            'tipo_conversao': 'jpg_para_pdf',
            'arquivo': arquivo,
        })

        self.assertEqual(resposta.status_code, 302)
        self.assertIn('/contas/entrar/', resposta.url)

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

    @override_settings(LIMITE_BYTES_RESULTADO=1)
    def test_zip_de_imagens_recusa_saida_acima_do_limite(self):
        with self.assertRaisesRegex(ErroArquivo, 'resultado ficou grande demais'):
            converter_pdf_para_png(SimpleUploadedFile('duas.pdf', criar_pdf(2)))
        with self.assertRaisesRegex(ErroArquivo, 'resultado ficou grande demais'):
            converter_pdf_para_jpg(SimpleUploadedFile('duas.pdf', criar_pdf(2)))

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

    @override_settings(LIMITE_PAGINAS_PDF=2)
    def test_operacao_juntar_recusa_total_de_paginas_acima_do_limite(self):
        arquivos = [
            SimpleUploadedFile('um.pdf', criar_pdf(1)),
            SimpleUploadedFile('dois.pdf', criar_pdf(2)),
        ]
        with self.assertRaisesRegex(ErroArquivo, 'resultaria em 3 páginas'):
            processar_arquivos_pdf('juntar', arquivos)

    @override_settings(LIMITE_TOTAL_BYTES_PDF=1)
    def test_operacao_juntar_recusa_tamanho_combinado_acima_do_limite(self):
        arquivos = [
            SimpleUploadedFile('um.pdf', criar_pdf()),
            SimpleUploadedFile('dois.pdf', criar_pdf()),
        ]
        with self.assertRaisesRegex(ErroArquivo, 'tamanho total'):
            processar_arquivos_pdf('juntar', arquivos)

    def test_operacao_organizacao_recusa_selecao_de_pagina_repetida(self):
        arquivo = SimpleUploadedFile('origem.pdf', criar_pdf(3))
        with self.assertRaisesRegex(ErroArquivo, 'Não repita páginas'):
            processar_arquivos_pdf('extrair', [arquivo], '1,1')

    def test_operacao_organizacao_recusa_pdf_corrompido(self):
        arquivo = SimpleUploadedFile('corrompido.pdf', b'%PDF-isto esta corrompido')
        with self.assertRaises(ErroArquivo):
            processar_arquivos_pdf('dividir', [arquivo])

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

    @override_settings(LIMITE_BYTES_RESULTADO=1)
    def test_zip_da_operacao_dividir_recusa_saida_acima_do_limite(self):
        arquivo = SimpleUploadedFile('origem.pdf', criar_pdf(3), content_type='application/pdf')

        with self.assertRaisesRegex(ErroArquivo, 'resultado ficou grande demais'):
            processar_arquivos_pdf('dividir', [arquivo])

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
        self.assertEqual(leitor.trailer['/Encrypt']['/V'], 5)
        self.assertTrue(leitor.decrypt('SenhaSegura123!'))
        self.assertFalse(leitor.decrypt('SenhaIncorreta!'))
        self.assertEqual(nome, 'documento-protegido.pdf')
        self.assertEqual(tipo, 'application/pdf')
        saida.close()

    def test_protecao_pdf_aceita_limites_de_senha_e_recusa_tamanhos_invalidos(self):
        for senha in ('12345678', 's' * 128):
            arquivo = SimpleUploadedFile('origem.pdf', criar_pdf())
            saida, _, _ = proteger_pdf_com_senha(arquivo, senha)
            self.assertTrue(PdfReader(saida).is_encrypted)
            saida.close()
        for senha in ('1234567', 's' * 129):
            with self.subTest(tamanho=len(senha)):
                with self.assertRaisesRegex(ErroArquivo, 'entre 8 e 128'):
                    proteger_pdf_com_senha(SimpleUploadedFile('origem.pdf', criar_pdf()), senha)

    def test_protecao_pdf_recusa_arquivo_corrompido_com_erro_controlado(self):
        arquivo = SimpleUploadedFile('privado.pdf', b'%PDF-conteudo-corrompido')

        with self.assertRaisesRegex(ErroArquivo, 'Não foi possível proteger este PDF') as contexto:
            proteger_pdf_com_senha(arquivo, 'SenhaSegura123!')
        self.assertNotIn('privado.pdf', str(contexto.exception))

    def test_formulario_protecao_recusa_confirmacao_divergente(self):
        formulario = FormularioProtecaoPDF(data={
            'senha': 'SenhaSegura123!',
            'confirmar_senha': 'SenhaDiferente123!',
        }, files={'arquivo': SimpleUploadedFile('origem.pdf', criar_pdf())})

        self.assertFalse(formulario.is_valid())
        self.assertIn('confirmar_senha', formulario.errors)

    def test_protecao_fecha_saida_temporaria_quando_limite_e_excedido(self):
        saida = SpooledTemporaryFile(mode='w+b')
        with patch('conversoes.servicos.organizacao_pdf.SpooledTemporaryFile', return_value=saida):
            with self.assertRaisesRegex(ErroArquivo, 'grande demais'):
                with override_settings(LIMITE_BYTES_RESULTADO=1):
                    proteger_pdf_com_senha(SimpleUploadedFile('origem.pdf', criar_pdf()), 'SenhaSegura123!')
        self.assertTrue(saida.closed)

    def test_validacao_docx_aceita_documento_gerado_e_recusa_zip_invalido(self):
        validar_arquivo(SimpleUploadedFile('documento.docx', criar_docx()), 'docx')
        casos_invalidos = (
            ('renomeado.docx', b'isto nao e zip'),
            ('documento.zip', criar_docx()),
        )
        for nome, dados in casos_invalidos:
            with self.subTest(nome=nome):
                with self.assertRaises(ErroArquivo):
                    validar_arquivo(SimpleUploadedFile(nome, dados), 'docx')

    def test_validacao_docx_recusa_zip_sem_componentes_obrigatorios_e_xml_ruim(self):
        incompleto = BytesIO()
        with zipfile.ZipFile(incompleto, 'w') as pacote:
            pacote.writestr('word/document.xml', '<document/>')
        corrompido = BytesIO()
        with zipfile.ZipFile(corrompido, 'w') as pacote:
            pacote.writestr('[Content_Types].xml', '<Types/>')
            pacote.writestr('_rels/.rels', '<Relationships/>')
            pacote.writestr('word/document.xml', '<document>')
        for dados in (incompleto.getvalue(), corrompido.getvalue()):
            with self.assertRaises(ErroArquivo):
                validar_arquivo(SimpleUploadedFile('documento.docx', dados), 'docx')

    @override_settings(LIMITE_BYTES_DOCX_DESCOMPACTADO=10)
    def test_validacao_docx_recusa_limite_descompactado(self):
        with self.assertRaisesRegex(ErroArquivo, 'incompleto ou inválido'):
            validar_arquivo(SimpleUploadedFile('documento.docx', criar_docx()), 'docx')

    def test_pagina_proteger_pdf_e_publica_mas_post_exige_login(self):
        resposta = self.client.get('/proteger-pdf/')
        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, 'criptografada')

        resposta_senhas_diferentes = self.client.post('/proteger-pdf/', {
            'senha': 'SenhaSegura123!',
            'confirmar_senha': 'OutraSenha123!',
        })
        self.assertEqual(resposta_senhas_diferentes.status_code, 302)
        self.assertIn('/contas/entrar/', resposta_senhas_diferentes.url)

    def test_visitante_nao_pode_juntar_pdfs(self):
        resposta = self.client.post('/organizar-pdf/', {
            'operacao': 'juntar',
            'arquivos': [
                SimpleUploadedFile('um.pdf', criar_pdf(), content_type='application/pdf'),
                SimpleUploadedFile('dois.pdf', criar_pdf(2), content_type='application/pdf'),
            ],
        })

        self.assertEqual(resposta.status_code, 302)
        self.assertIn('/contas/entrar/', resposta.url)

    def test_formulario_recusa_extensao_incorreta(self):
        arquivo = SimpleUploadedFile('imagem.jpg', b'conteudo', content_type='image/jpeg')
        formulario = FormularioConversao(
            data={'tipo_conversao': 'png_para_pdf'},
            files={'arquivo': arquivo},
        )

        self.assertFalse(formulario.is_valid())
        self.assertIn('arquivo', formulario.errors)

    def test_formulario_recusa_png_com_extensao_correta_e_conteudo_jpeg(self):
        buffer = BytesIO()
        Image.new('RGB', (24, 24), 'white').save(buffer, format='JPEG')
        arquivo = SimpleUploadedFile('falso.png', buffer.getvalue(), content_type='image/png')
        formulario = FormularioConversao(
            data={'tipo_conversao': 'png_para_pdf'},
            files={'arquivo': arquivo},
        )

        self.assertFalse(formulario.is_valid())
        self.assertIn('PNG', str(formulario.errors))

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

    def test_visitante_nao_consegue_converter_png(self):
        buffer = BytesIO()
        Image.new('RGB', (24, 24), 'white').save(buffer, format='PNG')
        arquivo = SimpleUploadedFile('imagem.png', buffer.getvalue(), content_type='image/png')

        resposta = self.client.post('/conversor/', {
            'tipo_conversao': 'png_para_pdf',
            'arquivo': arquivo,
        })

        self.assertEqual(resposta.status_code, 302)
        self.assertIn('/contas/entrar/', resposta.url)

    def test_visitante_nao_recebe_processamento_de_arquivo_sem_login(self):
        arquivo = SimpleUploadedFile('imagem.png', b'invalido', content_type='image/png')

        resposta = self.client.post('/conversor/', {
            'tipo_conversao': 'png_para_pdf',
            'arquivo': arquivo,
        })

        self.assertEqual(resposta.status_code, 302)
        self.assertIn('/contas/entrar/', resposta.url)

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

    def test_editor_e_exportacao_docx_exigem_login(self):
        resposta_editor = self.client.get('/editor-word/')
        resposta_exportacao = self.client.post(
            '/editor-word/exportar/',
            data=json.dumps({'blocos': [{'tipo': 'paragrafo', 'texto': 'anônimo'}]}),
            content_type='application/json',
        )

        self.assertEqual(resposta_editor.status_code, 302)
        self.assertEqual(resposta_exportacao.status_code, 302)
        self.assertIn('/contas/entrar/', resposta_editor.url)
        self.assertIn('/contas/entrar/', resposta_exportacao.url)

    def test_editor_autenticado_exporta_docx(self):
        from contas.models import Usuario

        usuario = Usuario.objects.create_user(
            email='editor@exemplo.com',
            nome='Pessoa Editora',
            password='SenhaPyPdf!12345',
        )
        self.client.force_login(usuario)

        resposta_editor = self.client.get('/editor-word/')
        resposta_exportacao = self.client.post(
            '/editor-word/exportar/',
            data=json.dumps({'blocos': [{'tipo': 'paragrafo', 'texto': 'Conteúdo revisado'}]}),
            content_type='application/json',
        )
        conteudo_docx = b''.join(resposta_exportacao.streaming_content)

        self.assertEqual(resposta_editor.status_code, 200)
        self.assertEqual(resposta_exportacao.status_code, 200)
        self.assertIn('officedocument.wordprocessingml.document', resposta_exportacao['Content-Type'])
        self.assertEqual(Document(BytesIO(conteudo_docx)).paragraphs[0].text, 'Conteúdo revisado')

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
