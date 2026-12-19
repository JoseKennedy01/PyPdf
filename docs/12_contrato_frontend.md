# Contrato de integração — Front-end e Back-end

Este documento define como os templates de Thiago se conectam às rotas criadas por Kennedy. A interface deve usar formulários HTML do Django, sem autenticação em JavaScript.

## Rotas

| Nome Django | Caminho | Acesso | Uso |
|---|---|---|---|
| `conversoes:pagina_inicial` | `/` | Público | Página inicial |
| `contas:cadastro` | `/contas/cadastro/` | Público | Cadastro |
| `contas:entrar` | `/contas/entrar/` | Público | Login |
| `contas:sair` | `/contas/sair/` | Autenticado, somente POST | Encerrar sessão |
| `conversoes:conversor` | `/conversor/` | GET público; POST autenticado com CSRF | Exibir o conversor e executar conversões |
| `conversoes:organizar_pdf` | `/organizar-pdf/` | GET público; POST autenticado com CSRF | Juntar, dividir, extrair, excluir ou reordenar páginas |
| `conversoes:proteger_pdf` | `/proteger-pdf/` | GET público; POST autenticado com CSRF | Baixar cópia criptografada com AES-256 |
| `conversoes:editor_word` | `/editor-word/` | Autenticado | Abrir e editar DOCX |
| `conversoes:exportar_word_editado` | `/editor-word/exportar/` | POST autenticado com CSRF | Exportar DOCX editado |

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
- Campos: `tipo_conversao`, `modo_pdf_word` (opcional) e `arquivo`.
- Valores aceitos em `tipo_conversao`: `pdf_para_png`, `pdf_para_jpg`, `png_para_pdf`, `jpg_para_pdf`, `pdf_para_word` e `word_para_pdf`.
- `modo_pdf_word` aceita `preservar_visual` ou `texto_editavel`; aplica-se a PDF → Word.
- O formulário deve incluir `{% csrf_token %}`.
- Erros ficam em `formulario`.
- A validação no navegador é apenas conveniência; o servidor repete as validações.
- GET `/conversor/` é público e aceita tipo inicial somente se `retomar=1` e o tipo pertencer ao MVP.
- Visitantes podem consultar a página, mas precisam entrar para enviar arquivos. O servidor redireciona para login e preserva apenas um destino local seguro; o arquivo não é salvo para retomada.
- O arquivo é processado para download direto e não é guardado na conta nem em histórico.
- A interface deve indicar que é necessário entrar antes do processamento. O servidor sempre repete a verificação de autenticação, CSRF e validação do arquivo.

## Downloads e limites

- PDF com uma página: resposta baixa um PNG.
- PDF com uma página em JPG: resposta baixa um JPG.
- PDF com 2 a 15 páginas: resposta baixa um ZIP com uma imagem PNG por página.
- PDF com 2 a 15 páginas em JPG: resposta baixa um ZIP com uma imagem JPG por página.
- PDF com mais de 15 páginas: rejeitado com erro no campo `arquivo`.
- PNG válido: resposta baixa um PDF de uma página.
- JPG válido (`.jpg` ou `.jpeg`): resposta baixa um PDF de uma página.
- Limite por arquivo: 15 MiB; operações de organização somam no máximo 30 MiB.
- Limite configurado para o arquivo de saída, incluindo ZIP: 200 MiB.
- PDFs protegidos de entrada são recusados nas conversões/organização; a página `proteger_pdf` aceita PDF sem senha e aplica criptografia AES-256 após confirmar senha de 8 a 128 caracteres.
- As respostas das conversões são downloads; não há endpoint AJAX para conversão nesta etapa. A exportação do documento editado pelo editor Word é uma rota autenticada que recebe JSON e devolve DOCX.

## Organização de páginas

- Organização recebe `operacao`, `paginas` quando aplicável e os arquivos no campo múltiplo `arquivos`.
- `juntar` recebe 2 a 10 PDFs; `dividir` recebe um PDF e retorna ZIP com um PDF por página.
- `extrair`, `excluir` e `reordenar` recebem um PDF e usam páginas começando em 1, por exemplo `1,3-5`; reordenação lista cada página exatamente uma vez.
- Cada arquivo tem limite de 15 MB; a operação combinada limita a 30 MB e 15 páginas.
- Os arquivos de entrada não são alterados nem persistidos.

## Responsabilidades

Kennedy mantém models, forms Python, views, serviços, validadores e URLs Django. Thiago mantém os templates, CSS e JavaScript. Se um ajuste exigir mudanças nos dois lados, os dois combinam a interface necessária antes de editar arquivos do outro.
