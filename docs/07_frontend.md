# Interface web — PyPdf

## Abordagem recomendada

Começar com templates HTML renderizados pelo Django, CSS e JavaScript pequeno. Não há necessidade inicial de SPA ou aplicação front-end separada.

Nomes próprios do projeto serão em português quando possível, como estilos/principal.css e scripts/conversor.js. Convenções necessárias do Django permanecem compatíveis.

## Páginas previstas

- Início com operações do MVP.
- Cadastro com nome, e-mail e senha.
- Login e logout.
- Formulário PDF → PNG.
- Formulário PNG → PDF.
- Estado de processamento e link de download.
- Mensagens para formato, limite, senha e falha.

## Experiência de envio

- Mostrar formatos aceitos, limite 15 MB e limite de 15 páginas para PDF perto do campo.
- Uma operação por envio no MVP.
- Permitir trocar o arquivo antes de enviar.
- Validações no navegador servem para conveniência; o servidor sempre valida.
- Informar que PDF multipágina retorna ZIP.
- Não exibir documento de upload por URL pública.
- Indicador de progresso pode ser adicionado após o fluxo básico.

## Acessibilidade

Associar rótulos aos campos, suportar teclado, ligar erros aos campos e não usar só cor para indicar resultado. Planejar layout responsivo. Não declarar conformidade com padrão sem auditoria.

## Diretórios

- `templates/`: templates comuns.
- `templates/contas/`: páginas de cadastro e login.
- `templates/conversoes/`: páginas de conversão.
- `estaticos/css/`: CSS.
- `estaticos/js/`: JavaScript.

Esta estrutura foi confirmada. Thiago criará e manterá os templates e arquivos estáticos em `feature/base-frontend`.
