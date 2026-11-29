# Arquitetura — PyPdf

## Objetivo e situação

Esta arquitetura foi aprovada por Kennedy e Thiago e orienta o primeiro Back-end do MVP. A interface de Thiago será integrada por Pull Request separado.

## Recomendação

Usar um monólito Django renderizado no servidor: Django entrega templates HTML e recebe formulários de conversão; CSS e JavaScript complementam a interface. Não há necessidade inicial de uma API separada ou de um front-end SPA, o que reduz configuração e manutenção para uma equipe de duas pessoas.

A lógica de processamento deve ficar em serviços separados das views. Assim, uma view trata a requisição HTTP e autenticação, enquanto o serviço trata da conversão.

## Componentes

| Componente | Responsabilidade |
|---|---|
| Navegador | Exibir páginas e enviar arquivos por formulário |
| Templates e arquivos estáticos | Interface, estilos e scripts |
| Aplicação contas | Cadastro, login e logout |
| Aplicação conversoes | Upload, validação, autorização e resposta de download |
| Validadores | Tamanho, assinatura e leitura do documento |
| Serviços | Orquestração de cada conversão sem lógica HTTP |
| Adaptadores | Isolar bibliotecas ou executáveis externos |
| Área temporária privada | Arquivos de entrada e saída durante a tarefa |
| Django e banco | Contas, sessão e eventual metadado mínimo de tarefas |

## Fluxo recomendado

1. Usuário autenticado envia um arquivo.
2. O navegador pode verificar extensão e tamanho para orientar o usuário, mas isso não é uma proteção de segurança.
3. Django verifica sessão, CSRF e limite de upload.
4. Validador verifica assinatura real e se o documento pode ser aberto.
5. Serviço converte usando arquivos temporários que não são servidos como mídia pública.
6. Aplicação confirma formato e existência do resultado.
7. Download é liberado apenas à conta proprietária da tarefa.
8. Saídas temporárias são fechadas ao concluir o download; política de limpeza e retenção para falhas e produção permanece pendente.

## Processamento

Para o MVP, recomenda-se processamento síncrono apenas com limites rigorosos de páginas, tempo e memória. O pedido HTTP permanece aberto durante a conversão. Se medições mostrarem que isso não atende, avaliar fila de tarefas e processo isolado antes de acrescentar OCR ou conversões pesadas.

## Login por e-mail

O modelo próprio `contas.Usuario`, baseado em AbstractUser, guarda nome e e-mail único e usa o e-mail para autenticação. Foi configurado antes da primeira migração.

Referência: [personalização do usuário no Django](https://docs.djangoproject.com/en/6.1/topics/auth/customizing/).

## Limites

Hospedagem, banco de produção, fila e provedor de e-mail seguem em aberto. O protótipo usa SQLite, limita cada arquivo a 15 MB, PDFs a 15 páginas, cada página a 25 milhões de pixels e renderiza a 150 DPI. Esses limites devem ser avaliados com amostras e recursos reais antes da implantação.
