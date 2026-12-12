# Estratégia de testes — PyPdf

## Ferramentas

O projeto começou com o executor incluído no Django e `django.test.TestCase`, sem dependência adicional. Avaliar pytest/pytest-django se a equipe encontrar benefício. Ruff pode ser usado como ferramenta de desenvolvimento para lint e formatação; tem licença MIT.

Django documenta seu framework e integração com outros executores: [testes Django](https://docs.djangoproject.com/en/6.1/topics/testing/). [Licença Ruff](https://github.com/astral-sh/ruff/blob/main/LICENSE).

## Camadas de teste

### Unidade
Regras de tamanho/formato, nomes de saída, ZIP, mapeamento de erros e autorização de tarefas.

### Integração
Upload anônimo/autenticado, CSRF, chamada ao serviço, download e limpeza.

### Conversão
PDF sintético de uma e várias páginas, PNG válido, formato inválido, arquivo protegido e conferência da quantidade/formato da saída.

### Segurança
Extensão falsa, arquivos vazios/corrompidos, nome com caminho/Unicode, limite 15 MiB, timeout, acesso de outra conta, logs e limites de recursos.

### Desempenho
Medir tempo e memória para combinações representativas de páginas e resolução. Separar upload, conversão e download, registrar ambiente e não generalizar benchmark local para hospedagem.

## Organização futura

Os testes iniciais ficam em `contas/tests.py` e `conversoes/tests.py`. Arquivos de amostra são gerados por código; documentos privados ou reais não são armazenados no Git.

## Estado

Em 11/12/2026, `python manage.py test contas conversoes` executou 49 testes automatizados: todos passaram. A suíte cobre cadastro/login/logout, páginas públicas, bloqueio de POST anônimo, CSRF, as seis modalidades de conversão, organização de PDFs, PDFs protegidos, arquivo corrompido, formato/extensão incompatíveis, limite de 15 MiB (exato e um byte acima), PDFs no limite e acima de 15 páginas e limites de saída PNG/ZIP e autenticação/exportação do editor DOCX. Ainda faltam testes específicos para o modo PDF→DOCX de texto editável, carga concorrente, timeout de parsers em processo e medições de desempenho. Os resultados locais não são benchmark de produção.
