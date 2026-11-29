from django.contrib.auth.models import AbstractUser, UserManager
from django.db import models


class GerenciadorUsuario(UserManager):
    """Cria contas normalizando o e-mail usado para autenticação."""

    def get_by_natural_key(self, email):
        return self.get(email__iexact=email.strip())

    def _create_user(self, email, password, **extra_fields):
        if not email:
            raise ValueError('O e-mail é obrigatório.')
        email = self.normalize_email(email).lower()
        usuario = self.model(email=email, **extra_fields)
        usuario.set_password(password)
        usuario.save(using=self._db)
        return usuario

    def create_user(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', False)
        extra_fields.setdefault('is_superuser', False)
        return self._create_user(email, password, **extra_fields)

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superusuários precisam ter is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superusuários precisam ter is_superuser=True.')
        return self._create_user(email, password, **extra_fields)


class Usuario(AbstractUser):
    username = None
    nome = models.CharField('nome', max_length=150)
    email = models.EmailField('e-mail', unique=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['nome']

    objects = GerenciadorUsuario()

    def save(self, *args, **kwargs):
        self.email = self.email.strip().lower()
        self.nome = self.nome.strip()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.email
