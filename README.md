# PyPdf

Aplicação web de conversão de documentos com Python e Django.

> **Status:** MVP local com páginas públicas e processamento gratuito mediante conta autenticada; editor básico de DOCX também exige login. Rate limit, infraestrutura e demais itens de implantação ainda impedem a publicação pública.

## Funcionalidades integradas

- Cadastro com nome, e-mail único e senha; login por e-mail e senha.
- Visitantes podem explorar as ferramentas; conversões, organização e proteção de PDFs exigem login. O processamento é gratuito.
- PDF para PNG ou JPG: uma imagem por página; ZIP quando houver várias.
- PNG ou JPG para PDF (uma imagem por arquivo).
- Organizar PDF: juntar PDFs, extrair páginas, excluir páginas e reordenar páginas por sequência.
- Proteger PDF com senha de abertura e criptografia AES-256.
- PDF para Word: preservação visual em imagens ou extração de texto com layout aproximado.
- Word para PDF: renderização DOCX com recusa de elementos não suportados.
- Editor DOCX básico para texto, títulos, listas e tabelas convertidas em texto.
- Limite de 15 MiB por arquivo, 15 páginas por PDF e 200 MiB por resultado.
- PDFs já protegidos por senha são recusados nas conversões e organização; a ferramenta dedicada aplica uma nova senha de abertura.
- Arquivos enviados não são guardados na conta; não há histórico nem colaboração em tempo real. As conversões retornam download direto.

## Escopo futuro

- PDF ↔ Excel (XLSX).
- PDF ↔ PowerPoint (PPTX).
- OCR para PDFs digitalizados.
- Compressão, edição e assinatura de PDF.
- Desbloqueio de PDFs com senha.
- Confirmação de e-mail e recuperação de senha.

PDF para Word editável é de melhor esforço; o modo visual mantém páginas como imagens e não permite editar o texto nelas.

## Tecnologias em uso

- Python no servidor; Django 6.1.3 e bibliotecas de processamento estão fixados em `requirements.txt`.
- HTML, CSS e JavaScript na interface.
- pypdfium2 para renderização de PDF, Pillow para imagens, pdfplumber para extração de texto, python-docx para DOCX e oxidocs para DOCX → PDF.
- As conversões atuais usam as bibliotecas descritas em [decisões técnicas](docs/04_decisoes_tecnicas.md); novas operações dependem de avaliação de qualidade, segurança e licença.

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
