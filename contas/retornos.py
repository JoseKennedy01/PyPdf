from urllib.parse import urlencode, urlsplit

from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme

from conversoes.constantes import TIPOS_CONVERSAO_PERMITIDOS


CHAVE_DESTINO_AUTENTICACAO = 'destino_autenticacao_seguro'


def destino_retorno_seguro(request, destino):
    """Aceita apenas caminhos locais seguros para retorno após autenticação."""
    if not isinstance(destino, str) or not destino.startswith('/') or destino.startswith('//'):
        return None
    if not url_has_allowed_host_and_scheme(
        destino,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return None

    partes = urlsplit(destino)
    if partes.scheme or partes.netloc:
        return None
    return destino


def destino_conversor(tipo_conversao):
    """Monta o retorno ao conversor sem carregar arquivo nem aceitar tipo arbitrário."""
    caminho = reverse('conversoes:conversor')
    if tipo_conversao not in TIPOS_CONVERSAO_PERMITIDOS:
        return caminho

    consulta = urlencode({'tipo_conversao': tipo_conversao, 'retomar': '1'})
    return f'{caminho}?{consulta}'
