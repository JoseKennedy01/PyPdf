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

Em 15/12/2026, `python manage.py test contas conversoes` executou 62 testes automatizados: todos passaram. A suíte cobre cadastro/login/logout, páginas públicas, bloqueio de POST anônimo, CSRF, as seis modalidades de conversão, PDF→DOCX visual e texto selecionável, páginas sem texto, validação positiva e negativa de DOCX (estrutura, XML, extensão e expansão), organização de PDFs, proteção AES-256, senha incorreta e limites de senha, arquivos corrompidos, limite de 15 MiB (exato e um byte acima), páginas/bytes combinados e limites de saída, além da autenticação/exportação do editor. Permanecem pendentes carga concorrente, timeout de parsers que rodam no processo, medições de desempenho e limpeza coordenada após encerramento abrupto. Os resultados locais não são benchmark de produção.

## Cobertura funcional complementar

`python manage.py test conversoes.testes_editor_funcional` executa testes com documentos sintéticos para leitura e exportação de Word, conversão PNG/PDF, ordem e dimensões de páginas, limites de páginas e remoção da pasta temporária após falha de conversão. Os testes usam arquivos gerados durante a execução. A validação completa da aplicação e as atividades especializadas devem ser registradas separadamente.

A execução complementar de 21 testes funcionais incluiu união com ordem preservada, conversão JPG/PDF, mensagens de seleção e formato, texto PDF/Word e limite de saída. A seleção não representa a suíte completa.
