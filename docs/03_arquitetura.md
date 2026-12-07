# Arquitetura — PyPdf

## Objetivo e situação

Esta arquitetura foi aprovada por Kennedy e Thiago e orienta o monólito Django atual. A interface e o acesso público ao conversor já estão integrados à `main`; este documento descreve o estado observado em 06/12/2026.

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

1. Visitante abre o GET do conversor e escolhe localmente o tipo e o arquivo.
2. A interface leva o visitante ao login sem enviar o arquivo; após autenticar, o tipo é preservado e o arquivo é escolhido novamente.
3. Django exige sessão autenticada e CSRF no POST de conversão.
4. Validador verifica tamanho, extensão, assinatura real e possibilidade de abrir o documento.
5. Serviço converte usando saídas temporárias que não são servidas como mídia pública.
6. A aplicação retorna o resultado como download direto; não mantém histórico do arquivo.
7. A resposta fecha a saída temporária ao concluir o download; política de limpeza após falhas e retenção em produção permanece pendente.

## Processamento

Para o MVP, recomenda-se processamento síncrono apenas com limites rigorosos de páginas, tempo e memória. O pedido HTTP permanece aberto durante a conversão. Se medições mostrarem que isso não atende, avaliar fila de tarefas e processo isolado antes de acrescentar OCR ou conversões pesadas.

## Login por e-mail

O modelo próprio `contas.Usuario`, baseado em AbstractUser, guarda nome e e-mail único e usa o e-mail para autenticação. Foi configurado antes da primeira migração.

Referência: [personalização do usuário no Django](https://docs.djangoproject.com/en/6.1/topics/auth/customizing/).

## Limites

Hospedagem, banco de produção, fila e provedor de e-mail seguem em aberto. O protótipo usa SQLite, limita cada arquivo a 15 MiB e PDFs a 15 páginas; páginas ficam limitadas a 25 milhões de pixels. PDF → PNG usa 150 DPI; o modo visual PDF → Word usa até 300 DPI adaptativo. Esses limites devem ser avaliados com amostras e recursos reais antes da implantação.
