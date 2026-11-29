# Contrato de integração — Front-end e Back-end

Este documento define como os templates de Thiago se conectam às rotas criadas por Kennedy. A interface deve usar formulários HTML do Django, sem autenticação em JavaScript.

## Rotas

| Nome Django | Caminho | Acesso | Uso |
|---|---|---|---|
| `conversoes:pagina_inicial` | `/` | Público | Página inicial |
| `contas:cadastro` | `/contas/cadastro/` | Público | Cadastro |
| `contas:entrar` | `/contas/entrar/` | Público | Login |
| `contas:sair` | `/contas/sair/` | Autenticado, somente POST | Encerrar sessão |
| `conversoes:conversor` | `/conversor/` | Autenticado | Página e envio de conversões |

Nos templates, preferir `{% url 'contas:entrar' %}` e os demais nomes de rota em vez de escrever caminhos fixos.

## Formulário de cadastro

- Método: `POST`.
- Destino: `contas:cadastro`.
- Campos: `nome`, `email`, `password1` e `password2`.
- O formulário deve incluir `{% csrf_token %}`.
- Erros de validação são disponibilizados por `formulario`.
- O cadastro válido autentica o usuário e redireciona para `/`.

## Formulário de login

- Método: `POST`.
- Destino: `contas:entrar`.
- Campos enviados pelo Django: `username` (recebe o e-mail) e `password`.
- O campo `username` deve ser apresentado visualmente como “E-mail”.
- O formulário deve incluir `{% csrf_token %}`.
- Erros estão no contexto `form` da view padrão de login.
- Login válido redireciona para `/`.

## Formulário do conversor

- Método: `POST`.
- Destino: `conversoes:conversor`.
- Atributo necessário: `enctype="multipart/form-data"`.
- Campos: `tipo_conversao` e `arquivo`.
- Valores aceitos em `tipo_conversao`: `pdf_para_png` e `png_para_pdf`.
- O formulário deve incluir `{% csrf_token %}`.
- Erros ficam em `formulario`.
- A validação no navegador é apenas conveniência; o servidor repete as validações.

## Downloads e limites

- PDF com uma página: resposta baixa um PNG.
- PDF com 2 a 15 páginas: resposta baixa um ZIP com uma imagem PNG por página.
- PDF com mais de 15 páginas: rejeitado com erro no campo `arquivo`.
- PNG válido: resposta baixa um PDF de uma página.
- Limite por arquivo: 15 MB.
- PDF protegido por senha: rejeitado.
- As respostas de conversão são downloads; não há resposta JSON nem endpoint AJAX nesta etapa.

## Responsabilidades

Kennedy mantém models, forms Python, views, serviços, validadores e URLs Django. Thiago mantém os templates, CSS e JavaScript. Se um ajuste exigir mudanças nos dois lados, os dois combinam a interface necessária antes de editar arquivos do outro.
