# Contrato de integração — Front-end e Back-end

Este documento define como os templates de Thiago se conectam às rotas criadas por Kennedy. A interface deve usar formulários HTML do Django, sem autenticação em JavaScript.

## Rotas

| Nome Django | Caminho | Acesso | Uso |
|---|---|---|---|
| `conversoes:pagina_inicial` | `/` | Público | Página inicial |
| `contas:cadastro` | `/contas/cadastro/` | Público | Cadastro |
| `contas:entrar` | `/contas/entrar/` | Público | Login |
| `contas:sair` | `/contas/sair/` | Autenticado, somente POST | Encerrar sessão |
| `conversoes:conversor` | `/conversor/` | GET público; POST autenticado | Exibir o conversor e executar conversões |
| `conversoes:editor_word` | `/editor-word/` | Autenticado | Carregar e editar texto básico de DOCX |
| `conversoes:exportar_word_editado` | `/editor-word/exportar/` | POST autenticado | Receber JSON editado e devolver DOCX |

Nos templates, preferir `{% url 'contas:entrar' %}` e os demais nomes de rota em vez de escrever caminhos fixos.

## Formulário de cadastro

- Método: `POST`.
- Destino: `contas:cadastro`.
- Campos: `nome`, `email`, `password1` e `password2`.
- O formulário deve incluir `{% csrf_token %}`.
- Erros de validação são disponibilizados por `formulario`.
- O cadastro válido autentica o usuário e redireciona para `/`.
- Se o cadastro for escolhido a partir de um fluxo de login com `next` seguro, o Back-end mantém somente o destino local na sessão e retorna ao conversor após o cadastro.

## Formulário de login

- Método: `POST`.
- Destino: `contas:entrar`.
- Campos enviados pelo Django: `username` (recebe o e-mail) e `password`.
- O campo `username` deve ser apresentado visualmente como “E-mail”.
- O formulário deve incluir `{% csrf_token %}`.
- Erros estão no contexto `form` da view padrão de login.
- Login válido retorna ao destino local seguro de `next`, se houver; caso contrário, redireciona para `/`.
- Destinos externos são rejeitados.
- Após login, o tipo escolhido pode ser enviado em `next=/conversor/?tipo_conversao=pdf_para_png&retomar=1`.

## Formulário do conversor

- Método: `POST`.
- Destino: `conversoes:conversor`.
- Atributo necessário: `enctype="multipart/form-data"`.
- Campos: `tipo_conversao` e `arquivo`.
- Valores aceitos em `tipo_conversao`: `pdf_para_png`, `png_para_pdf`, `pdf_para_word` e `word_para_pdf`. Para `pdf_para_word`, o campo opcional `modo_pdf_word` aceita `preservar_visual` ou `texto_editavel`; se omitido, o padrão é `preservar_visual`.
- O formulário deve incluir `{% csrf_token %}`.
- Erros ficam em `formulario`.
- A validação no navegador é apenas conveniência; o servidor repete as validações.
- GET `/conversor/` é público e aceita tipo inicial somente se `retomar=1` e o tipo pertencer ao MVP.
- POST anônimo é interrompido antes de chamar qualquer conversor e redirecionado ao login.
- Para levar o visitante ao login, a interface usa `next` com o caminho local do conversor, tipo permitido e `retomar=1`.
- O arquivo nunca deve ser enviado antes da autenticação, guardado em sessão ou restaurado automaticamente. Deve ser selecionado novamente após o retorno.

## Downloads e limites

- PDF com uma página em `pdf_para_png`: resposta baixa um PNG.
- PDF com 2 a 15 páginas em `pdf_para_png`: resposta baixa um ZIP com uma imagem PNG por página.
- PDF com mais de 15 páginas: rejeitado nas conversões PDF que aplicam esse limite.
- PNG válido: resposta baixa um PDF de uma página.
- PDF para Word: baixa um DOCX visual (páginas como imagens) ou com texto extraído, conforme `modo_pdf_word`.
- DOCX para PDF: baixa um PDF; conteúdo não suportado pelo renderizador é recusado com mensagem de erro.
- Limite por arquivo: 15 MiB.
- PDF protegido por senha: rejeitado.
- As respostas das conversões são downloads; não há endpoint AJAX para conversão nesta etapa. A exportação do documento editado pelo editor Word é uma rota autenticada que recebe JSON e devolve DOCX.

## Responsabilidades

Kennedy mantém models, forms Python, views, serviços, validadores e URLs Django. Thiago mantém os templates, CSS e JavaScript. Se um ajuste exigir mudanças nos dois lados, os dois combinam a interface necessária antes de editar arquivos do outro.
