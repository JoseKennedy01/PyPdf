# PyPdf

Aplicação web de conversão de documentos com Python e Django.

> **Status:** autenticação, conversões PDF/PNG e PDF/Word, editor básico de DOCX e fluxo público de acesso ao conversor estão integrados à `main`. A execução de conversões exige login.

## Funcionalidades integradas

- Cadastro com nome, e-mail único e senha; login por e-mail e senha.
- Visitantes podem abrir o conversor; executar conversões exige autenticação.
- PDF para PNG: uma imagem por página; ZIP quando houver várias (máximo de 15 páginas).
- PNG para PDF.
- PDF para Word (DOCX), em modo visual ou extração de texto aproximada.
- Word (DOCX) para PDF; o conversor recusa conteúdo não suportado.
- Edição básica de títulos, parágrafos e texto de tabelas em DOCX.
- Limite de 15 MiB por arquivo; PDFs protegidos por senha são recusados.

PDF para Word é de melhor esforço: o modo visual preserva aparência como imagens, e o modo editável extrai texto sem garantir o layout original. O editor DOCX não preserva imagens nem formatação avançada.

## Escopo futuro

- Conversões PDF ↔ Excel (XLSX).
- OCR para PDFs digitalizados.
- Bloqueio e desbloqueio de PDF com senha.
- Confirmação de e-mail e recuperação de senha.

## Tecnologias

- Python 3.14 e Django 6.1 no servidor.
- HTML, CSS e JavaScript na interface.
- Git e GitHub Desktop.
- pypdfium2 para renderização de PDF e geração de PNG.
- Pillow para validação de imagens e PNG → PDF.
- pdfplumber e python-docx para PDF/DOCX; oxidocs para DOCX → PDF.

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

Uploads são entrada não confiável. O Back-end valida formato e limite de 15 MiB, recusa PDFs protegidos por senha e limita PDFs a 15 páginas e 25 milhões de pixels por página nas conversões aplicáveis. Os resultados são temporários e entregues para download. Antes de uma implantação pública ainda será necessário configurar limites no servidor, isolamento, concorrência e monitoramento. Não envie credenciais, `.env`, documentos privados ou resultados ao repositório público.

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
