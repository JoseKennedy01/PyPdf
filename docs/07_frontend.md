# Interface web — PyPdf

## Abordagem recomendada

Começar com templates HTML renderizados pelo Django, CSS e JavaScript pequeno. Não há necessidade inicial de SPA ou aplicação front-end separada.

Nomes próprios do projeto serão em português quando possível, como estilos/principal.css e scripts/conversor.js. Convenções necessárias do Django permanecem compatíveis.

## Páginas previstas

- Início com operações implementadas e explicação dos limites.
- Cadastro com nome, e-mail e senha.
- Login e logout.
- Conversor visível a visitantes com PDF → PNG/JPG, PNG/JPG → PDF, PDF → Word e Word → PDF; execução exige login.
- Editor de DOCX para texto, títulos, listas e tabelas convertidas em texto.
- Página de organização visível a visitantes para juntar PDFs e extrair, excluir ou reordenar páginas; execução exige login.
- Página de proteção visível a visitantes para proteger PDF com senha de abertura; execução exige login.
- Mensagem de estado; a conversão retorna um download direto, sem página de resultado ou link intermediário.
- Mensagens para formato, limite, senha e falha.

## Referências de experiência

Foram consultados os catálogos e fluxos públicos do [iLovePDF](https://www.ilovepdf.com/help/documentation), [Smallpdf](https://smallpdf.com/pdf-tools), [PDF24](https://pdf24.tech/organize-pdf/), [Sejda](https://www.sejda.com/organize-pdf) e a documentação do [Acrobat para organizar páginas](https://helpx.adobe.com/en/pdf/acrobat_reference.pdf#page=27). Os padrões aproveitados são catálogo categorizado, ferramenta individual com uma ação principal, limites perto do upload e resultado descrito antes do envio. Essas plataformas também oferecem miniaturas e arrastar e soltar para ordenar páginas; a versão atual do PyPdf usa seleção por texto e ainda não oferece pré-visualização visual.

O editor DOCX não preserva imagens, comentários, colunas ou formatação avançada. Não há upload para armazenamento permanente nem histórico de documentos.

## Experiência de envio

- Mostrar formatos aceitos, limite de 15 MB e limite de 15 páginas para PDFs perto do campo.
- Uma operação por envio no MVP.
- Permitir trocar o arquivo antes de enviar.
- Validações no navegador servem para conveniência; o servidor sempre valida.
- Informar que PDF multipágina retorna ZIP.
- Não exibir documento de upload por URL pública.
- O envio assíncrono mostra estado de processamento, sucesso ou erro; não informa percentual porque o servidor não fornece progresso medido.
- O envio desativa o botão para evitar duplicidade, baixa o arquivo de resposta e reabilita o formulário em sucesso ou erro.
- Visitantes conseguem explorar as ferramentas e preparar opções. A interface encaminha para login ao iniciar uma ação protegida; tipo de conversão e modo são levados ao retorno quando suportados. Navegadores não permitem preservar uploads e senhas durante a autenticação, então eles precisam ser selecionados novamente.
- Os formulários e CTAs front-end orientam o fluxo de login; o back-end atual ainda aceita solicitações anônimas diretamente em conversão, organização e proteção. A exigência de autenticação também no servidor depende de alteração back-end.

## Acessibilidade

Associar rótulos aos campos, suportar teclado, ligar erros aos campos e não usar só cor para indicar resultado. Respeitar `prefers-reduced-motion` e usar estados anunciados por leitores de tela. As páginas foram planejadas para layout responsivo. Não declarar conformidade com padrão sem auditoria.

## Diretórios

- `templates/`: templates comuns.
- `templates/contas/`: páginas de cadastro e login.
- `templates/conversoes/`: páginas de conversão.
- `estaticos/css/`: CSS.
- `estaticos/js/`: JavaScript.

Esta estrutura foi confirmada. Thiago criará e manterá os templates e arquivos estáticos em `feature/base-frontend`.
