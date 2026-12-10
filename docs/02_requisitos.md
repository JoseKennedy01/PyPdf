## 1. Finalidade

Este documento registra os requisitos aprovados e o comportamento atual do MVP. As funcionalidades descritas foram comparadas com a implementação em 06/12/2026; lacunas de cobertura de testes continuam identificadas separadamente.

## 2. Requisitos funcionais

### RF-01 — Cadastro

A aplicação deverá permitir que uma pessoa crie uma conta antes de utilizar as conversões.

No MVP, o cadastro solicita nome, e-mail e senha. Login é por e-mail e senha. Confirmação de e-mail e recuperação de senha poderão ser definidas em versões futuras.

### RF-02 — Login

A aplicação deverá permitir que uma pessoa cadastrada entre na própria conta usando e-mail e senha para acessar as funcionalidades do MVP.

### RF-03 — Autenticação para processar arquivos

A página inicial e o GET `/conversor/` estarão disponíveis a visitantes. POSTs de conversão, organização e proteção de PDF deverão exigir autenticação e manter CSRF. Após login, o usuário deverá retornar com segurança à ferramenta escolhida.

### RF-04 — Converter PDF para PNG ou JPG

A aplicação deverá aceitar um PDF válido dentro do limite de tamanho e produzir uma imagem PNG ou JPG por página, conforme a opção escolhida.

Quando o PDF tiver mais de uma página, as imagens deverão ser disponibilizadas em um arquivo ZIP. Para um PDF de uma página, o resultado deverá ser uma imagem no formato escolhido.

### RF-05 — Converter PNG ou JPG para PDF

A aplicação deverá aceitar uma imagem PNG ou JPG válida dentro do limite de tamanho e produzir um PDF de uma página contendo essa imagem.

O suporte a várias imagens em uma única conversão e a ordenação dessas imagens ainda não fazem parte do requisito aprovado.

### RF-06 — Aplicar limite de tamanho

Cada arquivo enviado deverá respeitar o limite inicial de 15 MiB (15 × 1024 × 1024 bytes). PDFs também estão limitados a 15 páginas e páginas de até 25 milhões de pixels; PDF → PNG usa 150 DPI e PDF → Word visual usa até 300 DPI adaptativo.

### RF-07 — Tratar PDFs protegidos por senha

PDFs de entrada que já estejam protegidos por senha são recusados nas conversões e operações de organização. A ferramenta de proteção aceita PDF sem senha, aplica criptografia AES-256 e exige confirmação da senha de abertura. O sistema não armazena a senha. A pessoa deve ser avisada de que perder a senha pode impedir o acesso ao documento.

### RF-08 — Informar erros de entrada e processamento

A aplicação deverá informar quando não puder processar um arquivo por estar vazio, corrompido, em formato incompatível ou quando ocorrer uma falha durante a conversão.

A mensagem não deverá apresentar dados técnicos sensíveis nem expor detalhes internos do servidor.

### RF-09 — Disponibilizar o resultado

Após uma conversão concluída, a aplicação deverá permitir baixar o resultado correspondente: PNG, ZIP de imagens, PDF ou DOCX, conforme a operação. Os arquivos são temporários e entregues pela própria resposta; o sistema não mantém histórico de documentos.

### RF-10 — Converter PDF e Word

A aplicação deverá oferecer PDF → DOCX em modo visual (páginas como imagens) ou extração de texto editável aproximada. DOCX → PDF deverá recusar conteúdo não suportado pelo renderizador em vez de produzir resultado parcial. Ambas as conversões estão sujeitas ao limite de tamanho e de páginas aplicável. A fidelidade do layout não é garantida.

### RF-11 — Editar texto básico de DOCX

Usuários autenticados poderão carregar um DOCX e exportar uma cópia com títulos, parágrafos e texto de tabelas editados. O editor não preserva imagens nem toda a formatação do arquivo original; o documento não é salvo permanentemente na conta.

### RF-12 — Organizar páginas PDF

Visitantes poderão juntar de 2 a 10 PDFs, dividir um PDF em arquivos de uma página dentro de ZIP, extrair páginas, excluir páginas ou reordenar a sequência. Seleções usam números começando em 1 e intervalos como `1,3-5`. O limite combinado é de 30 MB e 15 páginas. A saída conserva as páginas originais sem rasterizá-las.

### RF-13 — Proteger PDF com senha

Visitantes poderão enviar PDF sem senha de até 15 MB e 15 páginas, informar e confirmar uma senha com 8 a 128 caracteres e baixar uma cópia criptografada com AES-256. A senha não é persistida. A interface não deve sugerir assinatura digital certificada ou segurança absoluta.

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
| PDF para PNG/JPG | Um PDF válido, de até 15 MB, 15 páginas e sem senha | Uma imagem do tipo escolhido por página; ZIP quando houver várias páginas |
| PNG/JPG para PDF | Uma imagem PNG ou JPG válida, de até 15 MB | Um PDF de uma página |

## 5. Situações que devem ser tratadas

| Situação | Comportamento esperado |
|---|---|
| Visitante abre `/conversor/` | Exibir a interface pública |
| Visitante envia arquivo para processamento | Redirecionar ao login e retornar à ferramenta após autenticação |
| Visitante envia uma conversão válida | Processar e devolver o arquivo sem exigir login |
| Arquivo acima de 15 MB | Recusar e informar o limite |
| Arquivo vazio | Recusar e informar que não há conteúdo para converter |
| Arquivo com extensão que não corresponde ao conteúdo | Recusar após validação do formato real |
| Arquivo corrompido ou inválido | Informar que não foi possível processá-lo |
| PDF protegido enviado para conversão/organização | Recusar e explicar a limitação |
| PDF sem senha enviado à proteção | Solicitar senha e confirmação; gerar cópia AES-256 |
| Falha durante a conversão | Informar que a operação falhou sem expor detalhes internos |
| PDF de várias páginas | Gerar uma imagem por página e disponibilizá-las em ZIP |
| PDF de uma página | Disponibilizar a imagem PNG ou JPG escolhida |
| PNG/JPG válido | Gerar e disponibilizar um PDF de uma página |

## 6. Critérios de aceitação

O MVP será considerado funcional quando os testes confirmarem que:

1. Uma pessoa pode se cadastrar com nome, e-mail e senha e entrar na própria conta usando e-mail e senha.
2. Visitantes abrem as páginas das ferramentas, mas precisam entrar para processar arquivos.
3. Um PDF válido dentro do limite produz uma imagem PNG ou JPG por página, conforme a opção escolhida.
4. PDFs com várias páginas retornam ZIP contendo as imagens do formato selecionado.
5. Um PDF de uma página retorna PNG ou JPG diretamente.
6. Um PNG ou JPG válido produz um PDF de uma página.
7. Arquivos acima do limite são recusados com uma mensagem clara.
8. Arquivos vazios, inválidos ou corrompidos não geram um resultado apresentado como válido.
9. PDFs já criptografados são recusados nas conversões e organização; a ferramenta de proteção gera uma cópia AES-256 e exige a senha correta para abrir.
10. Uma falha de conversão não expõe informações internas do servidor.
11. PDF → DOCX oferece modos visual e de texto extraído com suas limitações documentadas.
12. DOCX → PDF recusa conteúdo não suportado em vez de gerar saída parcial.
13. O editor Word exporta uma cópia DOCX sem salvar permanentemente o original.
14. A organização permite juntar, dividir, extrair, excluir e reordenar páginas respeitando os limites.
15. A proteção gera PDF AES-256 que solicita a senha correta para abrir.

## 7. Relação com testes futuros

Cada requisito funcional deverá ter testes que verifiquem seu caminho válido e seus casos de erro. Os testes devem cobrir páginas públicas, bloqueio de POST anônimo, CSRF, validações, conversões e operações PDF autenticadas. Cobertura de limite real de 15 MiB, arquivos corrompidos, PDFs protegidos e conversões DOCX/editor permanece parcial ou pendente.

O estado atualizado dos testes está registrado em [estratégia de testes](09_testes.md).

## 8. Fora do MVP

Ainda não implementados no MVP atual:

- PDF ↔ Excel.
- PDF ↔ PowerPoint.
- OCR.
- Ferramentas para comprimir, editar ou assinar PDFs.
- Desbloquear PDFs com senha.
- Conversão de várias imagens PNG para um PDF.
- Armazenamento permanente de documentos.

Esses itens poderão ser avaliados em etapas futuras.
