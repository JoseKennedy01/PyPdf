## 1. Finalidade

Este documento registra os requisitos aprovados e o comportamento atual do MVP. As funcionalidades descritas foram comparadas com a implementação em 06/12/2026; lacunas de cobertura de testes continuam identificadas separadamente.

## 2. Requisitos funcionais

### RF-01 — Cadastro

A aplicação deverá permitir que uma pessoa crie uma conta antes de utilizar as conversões.

No MVP, o cadastro solicita nome, e-mail e senha. Login é por e-mail e senha. Confirmação de e-mail e recuperação de senha poderão ser definidas em versões futuras.

### RF-02 — Login

A aplicação deverá permitir que uma pessoa cadastrada entre na própria conta usando e-mail e senha para acessar as funcionalidades do MVP.

### RF-03 — Acesso público à interface e conversão autenticada

A página inicial e o GET `/conversor/` deverão estar disponíveis a visitantes. A interface pode permitir que a pessoa escolha localmente o tipo e o arquivo, mas não deverá enviar o arquivo antes da autenticação. O POST de conversão deverá exigir sessão autenticada; uma pessoa sem sessão não poderá iniciar o processamento.

Quando um visitante tentar continuar, o fluxo deverá encaminhá-lo ao login e, depois da autenticação, retornar ao conversor com o tipo escolhido. O arquivo não será guardado para retomada e deverá ser selecionado novamente.

### RF-04 — Converter PDF para PNG

A aplicação deverá aceitar um PDF válido dentro do limite de tamanho e produzir uma imagem PNG por página.

Quando o PDF tiver mais de uma página, as imagens deverão ser disponibilizadas em um arquivo ZIP. Para um PDF de uma página, o resultado deverá ser uma imagem PNG.

### RF-05 — Converter PNG para PDF

A aplicação deverá aceitar uma imagem PNG válida dentro do limite de tamanho e produzir um PDF de uma página contendo essa imagem.

O suporte a várias imagens em uma única conversão e a ordenação dessas imagens ainda não fazem parte do requisito aprovado.

### RF-06 — Aplicar limite de tamanho

Cada arquivo enviado deverá respeitar o limite inicial de 15 MiB (15 × 1024 × 1024 bytes). PDFs também estão limitados a 15 páginas e páginas de até 25 milhões de pixels; PDF → PNG usa 150 DPI e PDF → Word visual usa até 300 DPI adaptativo.

### RF-07 — Recusar PDF protegido por senha

No MVP, PDFs protegidos por senha deverão ser recusados. A aplicação deverá explicar que o arquivo não pode ser processado nessa etapa.

Bloquear um PDF com senha e remover a senha de um PDF são funcionalidades futuras, ainda não implementadas.

### RF-08 — Informar erros de entrada e processamento

A aplicação deverá informar quando não puder processar um arquivo por estar vazio, corrompido, em formato incompatível ou quando ocorrer uma falha durante a conversão.

A mensagem não deverá apresentar dados técnicos sensíveis nem expor detalhes internos do servidor.

### RF-09 — Disponibilizar o resultado

Após uma conversão concluída, a aplicação deverá permitir baixar o resultado correspondente: PNG, ZIP de imagens, PDF ou DOCX, conforme a operação. Os arquivos são temporários e entregues pela própria resposta; o sistema não mantém histórico de documentos.

### RF-10 — Converter PDF e Word

A aplicação deverá oferecer PDF → DOCX em modo visual (páginas como imagens) ou extração de texto editável aproximada. DOCX → PDF deverá recusar conteúdo não suportado pelo renderizador em vez de produzir resultado parcial. Ambas as conversões estão sujeitas ao limite de tamanho e de páginas aplicável. A fidelidade do layout não é garantida.

### RF-11 — Editar texto básico de DOCX

Usuários autenticados poderão carregar um DOCX e exportar uma cópia com títulos, parágrafos e texto de tabelas editados. O editor não preserva imagens nem toda a formatação do arquivo original; o documento não é salvo permanentemente na conta.

## 3. Requisitos não funcionais

### RNF-01 — Custo

O serviço deverá ser gratuito para os usuários. As ferramentas e dependências escolhidas deverão ser gratuitas para o projeto e, preferencialmente, de código aberto.

Custos de hospedagem e operação ainda precisam ser avaliados.

### RNF-02 — Segurança de arquivos

O back-end deverá validar arquivos enviados e aplicar medidas contra conteúdo inválido, nomes maliciosos e consumo excessivo de recursos. Os controles específicos serão detalhados na documentação de segurança.

### RNF-03 — Limite de recursos

O sistema deverá aplicar no servidor o limite de 15 MiB, o limite inicial de 15 páginas por PDF e a dimensão máxima de imagem estabelecida para o protótipo. Tempo, memória e concorrência de produção ainda exigem medição.

### RNF-04 — Clareza de uso

A interface deverá explicar os formatos aceitos, o limite de tamanho, o resultado esperado e os motivos comuns de recusa.

### RNF-05 — Compatibilidade das ferramentas

As bibliotecas escolhidas deverão funcionar com Python e Django no ambiente planejado e ter licenças compatíveis com o projeto.

## 4. Entradas e saídas do MVP

| Operação | Entrada | Saída |
|---|---|---|
| PDF para PNG | Um PDF válido, de até 15 MiB, 15 páginas e sem senha | Uma imagem PNG por página; ZIP quando houver várias páginas |
| PNG para PDF | Uma imagem PNG válida, de até 15 MiB | Um PDF de uma página |
| PDF para Word | Um PDF válido, de até 15 MiB, 15 páginas e sem senha | DOCX visual ou com texto extraído, conforme o modo selecionado |
| Word para PDF | Um DOCX válido de até 15 MiB | PDF, ou erro se houver conteúdo não suportado |
| Editar Word | DOCX válido de até 15 MiB e conteúdo editado | Novo DOCX com texto e estilos básicos |

## 5. Situações que devem ser tratadas

| Situação | Comportamento esperado |
|---|---|
| Visitante abre `/conversor/` | Exibir a interface pública |
| Visitante tenta enviar conversão | Recusar processamento e solicitar login |
| Arquivo acima de 15 MiB | Recusar e informar o limite |
| Arquivo vazio | Recusar e informar que não há conteúdo para converter |
| Arquivo com extensão que não corresponde ao conteúdo | Recusar após validação do formato real |
| Arquivo corrompido ou inválido | Informar que não foi possível processá-lo |
| PDF protegido por senha | Recusar no MVP e explicar a limitação |
| Falha durante a conversão | Informar que a operação falhou sem expor detalhes internos |
| PDF de várias páginas | Gerar uma imagem por página e disponibilizá-las em ZIP |
| PDF de uma página | Disponibilizar uma imagem PNG |
| PNG válido | Gerar e disponibilizar um PDF de uma página |
| PDF para Word | Disponibilizar DOCX visual ou texto extraído conforme o modo escolhido |
| Word para PDF com conteúdo não suportado | Recusar com mensagem e não disponibilizar PDF parcial |

## 6. Critérios de aceitação

O MVP será considerado funcional quando os testes confirmarem que:

1. Uma pessoa pode se cadastrar com nome, e-mail e senha e entrar na própria conta usando e-mail e senha.
2. Visitantes abrem a página do conversor, mas não iniciam conversões sem login.
3. Um PDF válido dentro do limite produz uma imagem por página.
4. Um PDF de várias páginas resulta em ZIP contendo todas as imagens geradas.
5. Um PDF de uma página resulta em um PNG para download.
6. Um PNG válido produz um PDF de uma página.
7. Arquivos acima do limite são recusados com uma mensagem clara.
8. Arquivos vazios, inválidos ou corrompidos não geram um resultado apresentado como válido.
9. Um PDF protegido por senha é recusado no MVP.
10. Uma falha de conversão não expõe informações internas do servidor.
11. PDF → DOCX oferece modos visual e de texto extraído com suas limitações documentadas.
12. DOCX → PDF recusa conteúdo não suportado em vez de gerar saída parcial.
13. O editor Word exporta uma cópia DOCX sem salvar permanentemente o original.

## 7. Relação com testes futuros

Cada requisito funcional deverá ter testes que verifiquem seu caminho válido e seus casos de erro. Os testes atuais cobrem cadastro/login/logout, acesso público ao GET, bloqueio de POST anônimo, retorno seguro, CSRF e conversões básicas. Cobertura de limite real de upload, arquivos corrompidos e PDFs protegidos continua pendente.

O estado atualizado dos testes está registrado em [estratégia de testes](09_testes.md).

## 8. Fora do MVP

Não fazem parte do MVP atual:

- PDF ↔ Excel.
- OCR.
- Bloquear ou desbloquear PDFs.
- Conversão de várias imagens PNG para um PDF.
- Armazenamento permanente de documentos.

Esses itens poderão ser avaliados em etapas futuras.
