from django import forms

from .servicos.organizacao_pdf import OPERACOES_PDF


class FormularioOrganizacaoPDF(forms.Form):
    operacao = forms.ChoiceField(
        label='Operação',
        choices=tuple(OPERACOES_PDF.items()),
    )
    paginas = forms.CharField(
        label='Páginas',
        required=False,
        max_length=200,
        help_text='Use números e intervalos separados por vírgulas, como 1,3-5.',
    )
