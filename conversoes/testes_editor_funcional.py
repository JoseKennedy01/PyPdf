from io import BytesIO

from django.test import SimpleTestCase
from docx import Document

from .servicos.conversores import carregar_blocos_word, criar_word_de_blocos


class TestesFuncionaisEditorWord(SimpleTestCase):
    def test_documento_vazio_nao_gera_blocos(self):
        arquivo = BytesIO()
        Document().save(arquivo)
        arquivo.seek(0)
        self.assertEqual(carregar_blocos_word(arquivo), [])

    def test_leitura_e_exportacao_preservam_texto_e_estilos_basicos(self):
        documento = Document()
        documento.add_heading('Relatório', level=1)
        paragrafo = documento.add_paragraph()
        paragrafo.add_run('Olá ').bold = True
        paragrafo.add_run('mundo').italic = True
        arquivo = BytesIO()
        documento.save(arquivo)
        arquivo.seek(0)

        blocos = carregar_blocos_word(arquivo)
        saida = criar_word_de_blocos(blocos)
        try:
            resultado = Document(saida)
            self.assertEqual([p.text for p in resultado.paragraphs], ['Relatório', 'Olá mundo'])
            self.assertTrue(resultado.paragraphs[1].runs[0].bold)
            self.assertTrue(resultado.paragraphs[1].runs[1].italic)
        finally:
            saida.close()

    def test_tabela_e_exportada_com_texto_das_celulas(self):
        documento = Document()
        tabela = documento.add_table(rows=1, cols=2)
        tabela.cell(0, 0).text = 'Nome'
        tabela.cell(0, 1).text = 'Valor'
        arquivo = BytesIO()
        documento.save(arquivo)
        arquivo.seek(0)

        blocos = carregar_blocos_word(arquivo)
        self.assertEqual(blocos[0]['texto'], 'Nome | Valor')
        saida = criar_word_de_blocos(blocos)
        try:
            self.assertEqual(Document(saida).paragraphs[0].text, 'Nome | Valor')
        finally:
            saida.close()


class TestesFuncionaisImagens(SimpleTestCase):
    def test_png_para_pdf_e_volta(self):
        from django.core.files.uploadedfile import SimpleUploadedFile
        from PIL import Image
        from .servicos.conversores import converter_png_para_pdf, converter_pdf_para_png

        imagem = BytesIO()
        Image.new('RGB', (24, 24), 'white').save(imagem, format='PNG')
        arquivo = SimpleUploadedFile('imagem.png', imagem.getvalue())
        pdf, nome, tipo = converter_png_para_pdf(arquivo)
        try:
            self.assertEqual((nome, tipo), ('documento.pdf', 'application/pdf'))
            entrada = SimpleUploadedFile('documento.pdf', pdf.read())
            png, nome, tipo = converter_pdf_para_png(entrada)
            try:
                self.assertEqual((nome, tipo), ('pagina.png', 'image/png'))
                with Image.open(png) as resultado:
                    self.assertGreater(resultado.width, 0)
                    self.assertGreater(resultado.height, 0)
            finally:
                png.close()
        finally:
            pdf.close()


class TestesFuncionaisOrganizacaoPDF(SimpleTestCase):
    @staticmethod
    def criar_pdf_paginas():
        from pypdf import PdfWriter
        from django.core.files.uploadedfile import SimpleUploadedFile

        escritor = PdfWriter()
        for largura in (100, 200, 300):
            escritor.add_blank_page(width=largura, height=100)
        arquivo = BytesIO()
        escritor.write(arquivo)
        return SimpleUploadedFile('origem.pdf', arquivo.getvalue())

    def test_reordenar_preserva_ordem_solicitada(self):
        from pypdf import PdfReader
        from .servicos.organizacao_pdf import processar_arquivos_pdf

        saida, nome, tipo = processar_arquivos_pdf('reordenar', [self.criar_pdf_paginas()], '3,1,2')
        try:
            self.assertEqual((nome, tipo), ('paginas-reordenadas.pdf', 'application/pdf'))
            self.assertEqual([int(p.mediabox.width) for p in PdfReader(saida).pages], [300, 100, 200])
        finally:
            saida.close()

    def test_extrair_e_excluir_preservam_paginas_corretas(self):
        from pypdf import PdfReader
        from .servicos.organizacao_pdf import processar_arquivos_pdf

        for operacao, esperado in [('extrair', [100, 300]), ('excluir', [200])]:
            with self.subTest(operacao=operacao):
                saida, _, _ = processar_arquivos_pdf(operacao, [self.criar_pdf_paginas()], '1,3')
                try:
                    self.assertEqual([int(p.mediabox.width) for p in PdfReader(saida).pages], esperado)
                finally:
                    saida.close()

    def test_divisao_preserva_dimensoes_em_cada_arquivo(self):
        from zipfile import ZipFile
        from pypdf import PdfReader
        from .servicos.organizacao_pdf import processar_arquivos_pdf

        saida, _, _ = processar_arquivos_pdf('dividir', [self.criar_pdf_paginas()])
        try:
            with ZipFile(saida) as pacote:
                larguras = [int(PdfReader(BytesIO(pacote.read(nome))).pages[0].mediabox.width)
                            for nome in pacote.namelist()]
            self.assertEqual(larguras, [100, 200, 300])
        finally:
            saida.close()


class TestesFuncionaisDocumentosLongos(SimpleTestCase):
    def test_documento_com_varios_paragrafos_preserva_ordem(self):
        documento = Document()
        textos = [f'Parágrafo {indice}' for indice in range(1, 51)]
        for texto in textos:
            documento.add_paragraph(texto)
        arquivo = BytesIO()
        documento.save(arquivo)
        arquivo.seek(0)
        blocos = carregar_blocos_word(arquivo)
        saida = criar_word_de_blocos(blocos)
        try:
            self.assertEqual([p.text for p in Document(saida).paragraphs], textos)
        finally:
            saida.close()

    def test_paragrafos_vazios_nao_geram_blocos_adicionais(self):
        documento = Document()
        documento.add_paragraph('Primeiro')
        documento.add_paragraph('   ')
        documento.add_paragraph('Último')
        arquivo = BytesIO()
        documento.save(arquivo)
        arquivo.seek(0)
        self.assertEqual([b['texto'] for b in carregar_blocos_word(arquivo)], ['Primeiro', 'Último'])


class TestesFuncionaisTemporarios(SimpleTestCase):
    def test_pasta_temporaria_removida_apos_falha_de_conversao(self):
        from pathlib import Path
        from unittest.mock import patch
        from .excecoes import ErroArquivo
        from .servicos.conversores import converter_word_para_pdf

        arquivo = BytesIO()
        Document().save(arquivo)
        arquivo.seek(0)
        caminhos = []

        def falhar(origem, destino, **opcoes):
            caminhos.append(Path(origem).parent)
            raise OSError('falha simulada de conversão')

        with patch('conversoes.servicos.conversores.oxidocs.docx_to_pdf', side_effect=falhar):
            with self.assertRaises(ErroArquivo):
                converter_word_para_pdf(arquivo)
        self.assertEqual(len(caminhos), 1)
        self.assertFalse(caminhos[0].exists())
        self.assertEqual(arquivo.tell(), 0)


class TestesFuncionaisLimitesPaginas(SimpleTestCase):
    def test_operacao_aceita_total_no_limite_configurado(self):
        from django.test import override_settings
        from pypdf import PdfReader
        from .servicos.organizacao_pdf import processar_arquivos_pdf

        with override_settings(LIMITE_PAGINAS_PDF=3):
            saida, _, _ = processar_arquivos_pdf('extrair', [TestesFuncionaisOrganizacaoPDF.criar_pdf_paginas()], '1-3')
        try:
            self.assertEqual(len(PdfReader(saida).pages), 3)
        finally:
            saida.close()

    def test_operacao_informa_limite_de_paginas(self):
        from django.test import override_settings
        from .excecoes import ErroArquivo
        from .servicos.organizacao_pdf import processar_arquivos_pdf

        with override_settings(LIMITE_PAGINAS_PDF=2):
            with self.assertRaisesRegex(ErroArquivo, 'limite atual é 2 páginas'):
                processar_arquivos_pdf('extrair', [TestesFuncionaisOrganizacaoPDF.criar_pdf_paginas()], '1')


class TestesFuncionaisComplementares(SimpleTestCase):
    def test_juntar_preserva_ordem_dos_documentos(self):
        from django.core.files.uploadedfile import SimpleUploadedFile
        from pypdf import PdfReader
        from .servicos.organizacao_pdf import processar_arquivos_pdf

        primeiro = TestesFuncionaisOrganizacaoPDF.criar_pdf_paginas()
        segundo = SimpleUploadedFile('segundo.pdf', primeiro.read())
        primeiro.seek(0)
        saida, nome, tipo = processar_arquivos_pdf('juntar', [primeiro, segundo])
        try:
            self.assertEqual((nome, tipo), ('pdfs-juntos.pdf', 'application/pdf'))
            self.assertEqual([int(p.mediabox.width) for p in PdfReader(saida).pages],
                             [100, 200, 300, 100, 200, 300])
        finally:
            saida.close()

    def test_jpg_para_pdf_e_volta(self):
        from django.core.files.uploadedfile import SimpleUploadedFile
        from PIL import Image
        from .servicos.conversores import converter_jpg_para_pdf, converter_pdf_para_jpg

        imagem = BytesIO()
        Image.new('RGB', (32, 24), 'white').save(imagem, format='JPEG')
        pdf, _, _ = converter_jpg_para_pdf(SimpleUploadedFile('imagem.jpg', imagem.getvalue()))
        try:
            jpg, nome, tipo = converter_pdf_para_jpg(SimpleUploadedFile('documento.pdf', pdf.read()))
            try:
                self.assertEqual((nome, tipo), ('pagina.jpg', 'image/jpeg'))
                with Image.open(jpg) as resultado:
                    self.assertEqual(resultado.format, 'JPEG')
            finally:
                jpg.close()
        finally:
            pdf.close()

    def test_formulario_informa_formato_incompativel(self):
        from django.core.files.uploadedfile import SimpleUploadedFile
        from .forms import FormularioConversao

        formulario = FormularioConversao(
            data={'tipo_conversao': 'png_para_pdf'},
            files={'arquivo': SimpleUploadedFile('imagem.jpg', b'arquivo de teste')},
        )
        self.assertFalse(formulario.is_valid())
        self.assertIn('.png', str(formulario.errors['arquivo']))



class TestesFuncionaisMensagensPDF(SimpleTestCase):
    def test_selecao_vazia_orienta_usuario(self):
        from .excecoes import ErroArquivo
        from .servicos.organizacao_pdf import processar_arquivos_pdf

        with self.assertRaisesRegex(ErroArquivo, 'Informe as páginas'):
            processar_arquivos_pdf('extrair', [TestesFuncionaisOrganizacaoPDF.criar_pdf_paginas()], '')

    def test_exclusao_de_todas_as_paginas_informa_motivo(self):
        from .excecoes import ErroArquivo
        from .servicos.organizacao_pdf import processar_arquivos_pdf

        with self.assertRaisesRegex(ErroArquivo, 'excluiria todas as páginas'):
            processar_arquivos_pdf('excluir', [TestesFuncionaisOrganizacaoPDF.criar_pdf_paginas()], '1-3')
