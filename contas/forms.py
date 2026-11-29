from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import Usuario


class FormularioCadastro(UserCreationForm):
    email = forms.EmailField(label='E-mail')
    nome = forms.CharField(label='Nome', max_length=150)

    class Meta:
        model = Usuario
        fields = ('nome', 'email')

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        if Usuario.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('Já existe uma conta com este e-mail.')
        return email
