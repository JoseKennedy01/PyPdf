# Segurança e privacidade — PyPdf

## Princípio

Todo arquivo recebido é entrada não confiável. Extensão, nome, MIME informado pelo navegador ou tamanho, sozinhos, não provam que o arquivo é seguro.

## Controles implementados e recomendações restantes

O Back-end permite GET público do conversor, mas verifica autenticação antes de validar ou chamar um serviço em POST. Destinos de retorno após login e cadastro são limitados a caminhos locais seguros. O tipo de conversão é preservado apenas quando corresponde a uma opção do MVP; nenhum arquivo é guardado na sessão. A proteção CSRF continua ativa.

### Controles presentes no código

- Autenticação antes do POST de conversão e proteção CSRF.
- Validação de extensão e conteúdo para PDF, PNG e DOCX; limite de 15 MiB por arquivo.
- Limite de 15 páginas para as conversões PDF que o implementam e limite de pixels para renderização/imagem.
- Recusa de PDFs protegidos por senha nos fluxos de conversão PDF.
- Validação do pacote DOCX: estrutura ZIP, quantidade de membros e tamanho descompactado.
- Saídas temporárias; DOCX → PDF usa pasta temporária e timeout configurado.
- Destinos de retorno após autenticação limitados a caminhos locais seguros.

### Recomendações antes da implantação

Os controles locais não substituem limites do servidor nem isolamento. Antes de abrir o serviço em produção, configurar limite do corpo no proxy, isolamento e limites de CPU/memória/tempo para todos os conversores, concorrência e rate limit, limpeza de temporários após falhas, monitoramento e configuração segura do Django. PDF → PNG pode gerar arquivos de saída grandes: medir e definir limite agregado para ZIP. A implementação local ainda não tem benchmark de produção.

1. Limitar o corpo da requisição no servidor/proxy; a validação de 15 MiB no Django não substitui esse limite.
2. Executar todos os conversores com timeout, permissões mínimas e isolamento sem rede em serviço público.
3. Limitar e medir CPU, memória, tempo e concorrência; definir rate limit.
4. Definir limite agregado de saída para ZIPs e testar arquivos próximos aos limites.
5. Verificar limpeza após falhas e estabelecer rotina para resíduos órfãos.
6. Não registrar conteúdo, senha de PDF, token, nome original ou caminhos privados.
7. Em produção, manter DEBUG desativado, segredos em variáveis de ambiente e revisar HTTPS e cookies seguros.

Django recomenda limitar o corpo do upload no servidor web e alerta que não há validação universal que torne qualquer arquivo seguro. [Segurança de uploads no Django](https://docs.djangoproject.com/en/6.1/topics/security/#user-uploaded-content). Ler uploads em blocos evita picos de memória. [Uploads no Django](https://docs.djangoproject.com/en/6.1/ref/files/uploads/).

## Riscos e respostas

| Risco | Resposta proposta |
|---|---|
| Extensão ou MIME falsificados | Validar conteúdo real e tentar abrir com ferramenta apropriada |
| PDF malformado/ativo | Atualizar conversor e isolar processamento; conversão não é antivírus |
| PDF protegido por senha | Recusar no MVP; nunca tentar descobrir senha |
| Muitas páginas/resolução extrema | Limitar páginas e DPI, tempo, memória e concorrência |
| Path Traversal | Nome interno aleatório e diretório de tarefa; não concatenar nome enviado |
| ZIP Slip/ZIP Bomb | MVP não recebe ZIP; ao gerar ZIP usar nomes controlados e limites de quantidade/tamanho |
| Abuso de recursos | Limites no servidor, rate limit por conta/IP e concorrência limitada |
| Acesso ao resultado de outro usuário | Associar tarefa à conta e autorizar cada download |
| Vazamento por mensagem/log | Mensagens seguras; logs privados mínimos e sem conteúdo |

OCRmyPDF declara que não foi projetado para proteger contra malware em PDFs e recomenda isolamento para arquivos não confiáveis. [Segurança de PDFs no OCRmyPDF](https://ocrmypdf.readthedocs.io/en/latest/pdfsecurity.html).

## Credenciais e configuração

- Usar autenticação e hashing de senha do Django.
- Nunca armazenar senha em texto puro.
- Não versionar SECRET_KEY, credenciais, tokens, .env, uploads nem resultados.
- .env.example deve conter apenas valores fictícios.
- Revisar DEBUG, ALLOWED_HOSTS, HTTPS e cookies antes de publicar.
- [Checklist de implantação segura do Django](https://docs.djangoproject.com/en/6.1/howto/deployment/checklist/).

## Armazenamento: recomendação pendente

Recomenda-se não guardar documentos permanentemente. Manter cada conversão em pasta temporária fora do repositório e da raiz pública, identificada por token aleatório, e liberar o resultado somente à conta dona da tarefa. Apagar após download e usar rotina de limpeza para resíduos. O prazo exato para baixar deve ser aprovado por Kennedy e Thiago conforme limites da hospedagem.

## Pontos abertos

- Número máximo de páginas, DPI, tempo e concorrência.
- Prazo de download e hospedagem.
- Forma de rate limit do serviço.
- Verificação antivírus adicional, a reavaliar antes de abrir ao público.
- O isolamento tem de ser validado no servidor real; desenvolvimento local não representa essa proteção.
