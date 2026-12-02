# Estratégia de testes — PyPdf

## Ferramentas

O projeto começou com o executor incluído no Django e `django.test.TestCase`, sem dependência adicional. Avaliar pytest/pytest-django se a equipe encontrar benefício. Ruff pode ser usado como ferramenta de desenvolvimento para lint e formatação; tem licença MIT.

Django documenta seu framework e integração com outros executores: [testes Django](https://docs.djangoproject.com/en/6.1/topics/testing/). [Licença Ruff](https://github.com/astral-sh/ruff/blob/main/LICENSE).

## Camadas de teste

### Unidade
Regras de tamanho/formato, nomes de saída, ZIP, mapeamento de erros e autorização de tarefas.

### Integração
Upload autenticado, bloqueio sem login, CSRF, chamada ao serviço, download e limpeza.

### Conversão
PDF sintético de uma e várias páginas, PNG válido, formato inválido, arquivo protegido e conferência da quantidade/formato da saída.

### Segurança
Extensão falsa, arquivos vazios/corrompidos, nome com caminho/Unicode, limite 15 MB, timeout, acesso de outra conta, logs e limites de recursos.

### Desempenho
Medir tempo e memória para combinações representativas de páginas e resolução. Separar upload, conversão e download, registrar ambiente e não generalizar benchmark local para hospedagem.

## Organização futura

Os testes iniciais ficam em `contas/tests.py` e `conversoes/tests.py`. Arquivos de amostra são gerados por código; documentos privados ou reais não são armazenados no Git.

## Estado

Estado em 01/12/2026: 23 testes automatizados cobrem a página inicial pública, usuários e hash de senha, cadastro/login/logout, GET público do conversor, bloqueio de POST anônimo, ausência de chamada ao serviço por visitante, CSRF, retorno local seguro, recusa de destino externo, preservação do tipo entre GET e POST, conversões PNG/PDF e ZIP multipágina, validação de extensão e limite de páginas. `manage.py check` e a verificação de migrações também passam. Ainda faltam amostras PDF protegidas, limite real de 15 MB, arquivos corrompidos e medições de desempenho. Os resultados locais não são benchmark de produção.
