from django import forms

from .excecoes import ErroArquivo
from .validadores import validar_arquivo


class FormularioConversao(forms.Form):
    tipo_conversao = forms.ChoiceField(
        label='Tipo de conversão',
        choices=(
            ('pdf_para_png', 'PDF para PNG'),
            ('png_para_pdf', 'PNG para PDF'),
        ),
    )
    arquivo = forms.FileField(label='Arquivo')

    def clean_arquivo(self):
        arquivo = self.cleaned_data['arquivo']
        tipo = self.cleaned_data.get('tipo_conversao')
        tipo_esperado = 'pdf' if tipo == 'pdf_para_png' else 'png'
        try:
            validar_arquivo(arquivo, tipo_esperado)
        except ErroArquivo as erro:
            raise forms.ValidationError(str(erro)) from erro
        return arquivo
