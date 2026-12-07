# Back-end — PyPdf

## Abordagem recomendada

Django cuida de autenticação, sessão, CSRF, rotas, formulários e respostas. Serviços separados executam o processamento de documentos.

## Aplicações previstas

### contas
Cadastro com nome/e-mail/senha, login/logout e modelo de usuário. O e-mail único é configurado antes da primeira migração. Django auth cuida do hashing e da sessão.

### conversoes
Formulários de upload, autenticação da conversão, validadores e serviços PDF → PNG, PNG → PDF, PDF → DOCX e DOCX → PDF. O editor permite carregar e exportar texto básico em DOCX. Resultados são respostas de download; mensagens de validação são exibidas no formulário.

## Separação de responsabilidades

- `views.py`: autenticar, validar requisição, chamar serviço e responder HTTP.
- `forms.py`: validar os dados do formulário.
- validadores.py: verificar tipo, assinatura e limites.
- `servicos/`: orquestrar operações sem lógica HTTP.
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
- Definir timeout para biblioteca ou executável.
- Limpar em falha e periodicamente remover sobras.
- Não armazenar arquivos permanentemente nem criar histórico sem decisão da equipe.

## Respostas e implantação

O conversor permite GET público e exige autenticação e CSRF no POST. Tentativas anônimas são redirecionadas ao login com o tipo de conversão permitido preservado; o arquivo não é enviado nem guardado para retomada. O resultado é entregue como download na mesma resposta, sem histórico persistente. Exceções de arquivo são convertidas em mensagens seguras. `runserver` é somente para desenvolvimento; produção depende de servidor WSGI/ASGI, banco, proxy, limites de requisição e hospedagem a escolher.
