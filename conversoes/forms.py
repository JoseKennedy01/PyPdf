from django import forms

from .constantes import TIPOS_CONVERSAO
from .excecoes import ErroArquivo
from .validadores import validar_arquivo


class FormularioConversao(forms.Form):
    tipo_conversao = forms.ChoiceField(
        label='Tipo de conversão',
        choices=(
            ('pdf_para_png', 'PDF para PNG'),
            ('pdf_para_jpg', 'PDF para JPG'),
            ('png_para_pdf', 'PNG para PDF'),
            ('jpg_para_pdf', 'JPG para PDF'),
            ('pdf_para_word', 'PDF para Word'),
            ('word_para_pdf', 'Word para PDF'),
        ),
    )
    modo_pdf_word = forms.ChoiceField(
        label='Resultado do PDF para Word',
        choices=(
            ('preservar_visual', 'Preservar aparência (páginas como imagem)'),
            ('texto_editavel', 'Extrair texto editável (layout aproximado)'),
        ),
        initial='preservar_visual',
        required=False,
    )
    arquivo = forms.FileField(label='Arquivo')

    def clean_modo_pdf_word(self):
        return self.cleaned_data.get('modo_pdf_word') or 'preservar_visual'

    def clean_arquivo(self):
        arquivo = self.cleaned_data['arquivo']
        tipo = self.cleaned_data.get('tipo_conversao')
        tipo_esperado = {
            'pdf_para_png': 'pdf',
            'pdf_para_jpg': 'pdf',
            'png_para_pdf': 'png',
            'jpg_para_pdf': 'jpg',
            'pdf_para_word': 'pdf',
            'word_para_pdf': 'docx',
        }.get(tipo)
        if tipo_esperado is None:
            return arquivo
        try:
            validar_arquivo(arquivo, tipo_esperado)
        except ErroArquivo as erro:
            raise forms.ValidationError(str(erro)) from erro
        return arquivo
