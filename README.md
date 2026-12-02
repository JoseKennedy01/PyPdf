# PyPdf

Aplicação web de conversão de documentos com Python e Django.

> **Status:** base inicial do Back-end e primeiras telas foram integradas à `main`. A experiência pública do conversor e o retorno após autenticação estão sendo desenvolvidos em branches separadas.

## MVP aprovado

- Cadastro com nome, e-mail único e senha; login por e-mail e senha.
- Visitantes podem abrir o conversor; executar conversões exige autenticação.
- PDF para PNG: uma imagem por página; ZIP quando houver várias.
- PNG para PDF.
- Limite de 15 MB por arquivo e 15 páginas por PDF.
- PDFs protegidos por senha são recusados.

## Escopo futuro

- PDF ↔ Word (DOCX).
- PDF ↔ Excel (XLSX).
- OCR para PDFs digitalizados.
- Bloqueio e desbloqueio de PDF com senha.

PDF para Word será de melhor esforço, sem promessa de fidelidade exata.

## Tecnologias planejadas

- Python 3.14 e Django 6.1 no servidor.
- HTML, CSS e JavaScript na interface.
- Git e GitHub Desktop.
- pypdfium2 para PDF → PNG.
- Pillow para PNG → PDF.
- Outras conversões e OCR serão avaliados conforme [decisões técnicas](docs/04_decisoes_tecnicas.md).

O repositório usa MIT. As dependências estão fixadas em `requirements.txt`; os avisos de licença de pypdfium2 e dos binários incluídos deverão ser preservados na distribuição.

## Documentação

- [Visão do produto](docs/01_visao_produto.md)
- [Requisitos](docs/02_requisitos.md)
- [Arquitetura](docs/03_arquitetura.md)
- [Decisões técnicas](docs/04_decisoes_tecnicas.md)
- [Segurança e privacidade](docs/05_seguranca.md)
- [Conversões](docs/06_conversoes.md)
- [Interface web](docs/07_frontend.md)
- [Back-end](docs/08_backend.md)
- [Estratégia de testes](docs/09_testes.md)
- [Execução local](docs/10_execucao.md)
- [Dados e arquivos](docs/11_dados_e_arquivos.md)
- [Contrato de integração com o Front-end](docs/12_contrato_frontend.md)

## Colaboração

Kennedy conduz o projeto com participação no front-end e back-end. Thiago participa mais do front-end e também auxilia no back-end. O fluxo combinado usa branches por tarefa e pull requests revisados em conjunto; main é a linha principal.

## Segurança

Uploads são entrada não confiável. O Back-end confere extensão, assinatura/formato e tamanho, bloqueia PDFs protegidos, limita PDFs a 15 páginas e renderiza em área temporária de memória/disco para download. Isso ainda precisa de revisão antes de uma implantação pública. Não envie credenciais, `.env`, documentos privados ou resultados ao repositório público.

## Execução

No PowerShell, a partir da pasta do repositório:

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py test contas conversoes
.\.venv\Scripts\python.exe manage.py runserver
```

As primeiras páginas HTML e estilos já estão no projeto. O banco de desenvolvimento é SQLite (`db.sqlite3`), ignorado pelo Git.
