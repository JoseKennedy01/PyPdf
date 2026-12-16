# Back-end — PyPdf

## Abordagem recomendada

Django cuida de autenticação, sessão, CSRF, rotas, formulários e respostas. Serviços separados executam o processamento de documentos.

## Aplicações previstas

### contas
Cadastro com nome/e-mail/senha, login/logout e modelo de usuário. O e-mail único é configurado antes da primeira migração. Django auth cuida do hashing e da sessão.

### conversoes
Formulários de upload, validadores e serviços PDF ↔ PNG/JPG, PDF ↔ DOCX, organização de páginas e proteção AES-256, com download direto e mensagens seguras. O editor DOCX exporta um arquivo novo com texto e estilos básicos.

## Separação de responsabilidades

- `views.py`: autenticar, validar requisição, chamar serviço e responder HTTP.
- `forms.py`: validar os dados do formulário.
- validadores.py: verificar tipo, assinatura e limites.
- `servicos/`: orquestrar operações sem lógica HTTP.
- `servicos/organizacao_pdf.py`: juntar, dividir, extrair, excluir, reordenar e proteger PDFs com pypdf.
- adaptadores/: encapsular biblioteca ou processo externo se a complexidade justificar.
- `models.py`: só criar modelo de tarefa se houver decisão de persistir metadados.

Arquivos do projeto podem usar português. Nomes estruturais padrão como manage.py, settings.py, urls.py e migrations/ permanecem conforme convenções e ferramentas Django.

## Usuário por e-mail

Implementado: usuário customizado Django baseado em AbstractUser, com nome e e-mail único, configurado em `AUTH_USER_MODEL` antes da primeira migração. Login utiliza e-mail e senha; confirmação e recuperação ficam fora do MVP.

Referências: [autenticação Django](https://docs.djangoproject.com/en/6.1/topics/auth/) e [customização de usuários](https://docs.djangoproject.com/en/6.1/topics/auth/customizing/).

## Upload e conversão

- Usar request.FILES e chunks quando adequado.
- Limitar corpo no servidor/proxy e no Django.
- Não confiar em nome, extensão ou content_type do cliente.
- Usar diretório temporário fora da pasta pública.
- Não montar caminhos com nome enviado pelo usuário.
- Definir timeout para biblioteca ou executável; DOCX → PDF tem 120 segundos. PDFium e pypdf permanecem no processo web, sem interrupção segura por timeout.
- Fechar saídas temporárias em falhas; DOCX → PDF usa TemporaryDirectory. Planejar varredura de órfãos após falhas abruptas.
- Medir e impor teto de 200 MiB aos arquivos gerados, incluindo PNG/JPG→PDF e PDF→DOCX em modo texto.
- Os limites aplicados são configurações centrais: 15 MiB por arquivo, 30 MiB combinados na organização de PDFs, 15 páginas, 25 milhões de pixels por página, 200 MiB por saída, 100 MiB descompactados e 5.000 entradas por DOCX, além de 5.000 blocos no editor. Esses valores são limites iniciais do MVP, não capacidade comprovada de produção.
- Não armazenar arquivos permanentemente nem criar histórico sem decisão da equipe.

## Respostas e implantação

As páginas das ferramentas permitem GET público; os POSTs que processam arquivos exigem login e CSRF. O editor DOCX também exige autenticação. O resultado é entregue como download direto na mesma resposta, sem endpoint ou histórico persistente. Exceções viram mensagens seguras, sem traceback ao usuário. `runserver` é somente para desenvolvimento; produção depende de servidor WSGI/ASGI, banco, proxy e hospedagem a escolher.
