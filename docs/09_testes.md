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

Em 07/12/2026, após a inclusão de PDF ↔ JPG, organização de páginas e proteção AES-256, `manage.py test` executou 36 testes automatizados: todos passaram, e o system check do Django não apontou problemas. A suíte cobre a página inicial pública, usuários e hash de senha, cadastro/login/logout, GET e POST públicos, CSRF, downloads PDF ↔ PNG/JPG, operações de juntar/dividir/extrair/excluir/reordenar páginas, validação das senhas e proteção criptografada. Ainda faltam amostras PDF protegidas de entrada, limite real de 15 MB, arquivos corrompidos, testes das conversões DOCX/editor, rate limit e medições de desempenho. Os resultados locais não são benchmark de produção. `makemigrations --check --dry-run` não foi repetido, pois nenhum modelo foi alterado nesta etapa.
