from django.test import TestCase

from .forms import FormularioCadastro
from .models import Usuario


class TestesUsuario(TestCase):
    def test_usuario_autentica_com_email_e_guarda_senha_com_hash(self):
        usuario = Usuario.objects.create_user(
            email='  Kennedy@exemplo.com ',
            nome=' Kennedy ',
            password='senha-segura-123',
        )

        self.assertEqual(usuario.email, 'kennedy@exemplo.com')
        self.assertEqual(usuario.nome, 'Kennedy')
        self.assertNotEqual(usuario.password, 'senha-segura-123')
        self.assertTrue(usuario.check_password('senha-segura-123'))
        self.assertEqual(
            Usuario.objects.get_by_natural_key('KENNEDY@EXEMPLO.COM'),
            usuario,
        )

    def test_cadastro_valida_nome_email_e_confirmacao_de_senha(self):
        formulario = FormularioCadastro(data={
            'nome': 'Kennedy',
            'email': 'kennedy@exemplo.com',
            'password1': 'senha-segura-123',
            'password2': 'senha-segura-123',
        })

        self.assertTrue(formulario.is_valid(), formulario.errors)

    def test_cadastro_recusa_email_ja_utilizado_ignorando_maiusculas(self):
        Usuario.objects.create_user(
            email='kennedy@exemplo.com',
            nome='Kennedy',
            password='senha-segura-123',
        )
        formulario = FormularioCadastro(data={
            'nome': 'Outra Pessoa',
            'email': 'KENNEDY@EXEMPLO.COM',
            'password1': 'senha-segura-123',
            'password2': 'senha-segura-123',
        })

        self.assertFalse(formulario.is_valid())
        self.assertIn('email', formulario.errors)

    def test_cadastro_cria_conta_e_inicia_sessao(self):
        resposta = self.client.post('/contas/cadastro/', {
            'nome': 'Pessoa PyPdf',
            'email': 'pessoa@exemplo.com',
            'password1': 'SenhaPyPdf!12345',
            'password2': 'SenhaPyPdf!12345',
        })

        self.assertEqual(resposta.status_code, 302)
        self.assertEqual(resposta['Location'], '/')
        self.assertTrue(Usuario.objects.filter(email='pessoa@exemplo.com').exists())
        self.assertIn('_auth_user_id', self.client.session)

    def test_login_autentica_por_email_e_logout_encerra_sessao(self):
        Usuario.objects.create_user(
            email='pessoa@exemplo.com',
            nome='Pessoa PyPdf',
            password='SenhaPyPdf!12345',
        )

        resposta_login = self.client.post('/contas/entrar/', {
            'username': 'PESSOA@EXEMPLO.COM',
            'password': 'SenhaPyPdf!12345',
        })
        self.assertEqual(resposta_login.status_code, 302)
        self.assertEqual(resposta_login['Location'], '/')
        self.assertIn('_auth_user_id', self.client.session)

        resposta_logout = self.client.post('/contas/sair/')
        self.assertEqual(resposta_logout.status_code, 302)
        self.assertEqual(resposta_logout['Location'], '/')
        self.assertNotIn('_auth_user_id', self.client.session)
