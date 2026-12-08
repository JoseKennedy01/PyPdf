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

    def __init__(self, *args, arquivos=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.arquivos = arquivos or []

    def clean(self):
        dados = super().clean()
        operacao = dados.get('operacao')
        paginas = dados.get('paginas', '').strip()
        if operacao in {'extrair', 'excluir', 'reordenar'} and not paginas:
            self.add_error('paginas', 'Informe os números das páginas para esta operação.')
        return dados


class FormularioProtecaoPDF(forms.Form):
    arquivo = forms.FileField(label='Arquivo PDF')
    senha = forms.CharField(
        label='Senha para abrir o PDF',
        min_length=8,
        max_length=128,
        widget=forms.PasswordInput(render_value=False),
    )
    confirmar_senha = forms.CharField(
        label='Confirme a senha',
        max_length=128,
        widget=forms.PasswordInput(render_value=False),
    )

    def clean(self):
        dados = super().clean()
        senha = dados.get('senha')
        confirmar = dados.get('confirmar_senha')
        if senha and confirmar and senha != confirmar:
            self.add_error('confirmar_senha', 'As senhas não coincidem.')
        return dados
