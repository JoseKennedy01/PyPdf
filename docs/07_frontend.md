# Interface web — PyPdf

## Abordagem recomendada

Começar com templates HTML renderizados pelo Django, CSS e JavaScript pequeno. Não há necessidade inicial de SPA ou aplicação front-end separada.

Nomes próprios do projeto serão em português quando possível, como estilos/principal.css e scripts/conversor.js. Convenções necessárias do Django permanecem compatíveis.

## Páginas previstas

- Início com operações implementadas e explicação dos limites.
- Cadastro com nome, e-mail e senha.
- Login e logout.
- Páginas públicas do conversor com PDF → PNG/JPG, PNG/JPG → PDF, PDF → Word e Word → PDF; enviar arquivos para processar exige login, e o processamento é gratuito.
- Editor de DOCX para texto, títulos, listas e tabelas convertidas em texto.
- Páginas públicas para juntar, dividir, extrair, excluir ou reordenar páginas; processar exige login.
- Página pública para conhecer a proteção com senha; processar exige login.
- Mensagem de estado; a conversão retorna um download direto, sem página de resultado ou link intermediário.
- Mensagens para formato, limite, senha e falha.

## Referências de experiência

Foram consultados os catálogos e fluxos públicos do [iLovePDF](https://www.ilovepdf.com/help/documentation), [Smallpdf](https://smallpdf.com/pdf-tools), [PDF24](https://pdf24.tech/organize-pdf/), [Sejda](https://www.sejda.com/organize-pdf) e a documentação do [Acrobat para organizar páginas](https://helpx.adobe.com/en/pdf/acrobat_reference.pdf#page=27). Os padrões aproveitados são catálogo categorizado, ferramenta individual com uma ação principal, limites perto do upload e resultado descrito antes do envio. Essas plataformas também oferecem miniaturas e arrastar e soltar para ordenar páginas; a versão atual do PyPdf usa seleção por texto e ainda não oferece pré-visualização visual.

O editor DOCX não preserva imagens, comentários, colunas ou formatação avançada. Não há upload para armazenamento permanente nem histórico de documentos.

## Experiência de envio

- Mostrar formatos aceitos e limite de 15 MB perto do campo. O limite de 15 páginas é validado no servidor, mas ainda não é exibido junto ao campo.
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
