## 1. Propósito

O PyPdf será uma aplicação web para conversão de documentos. O produto deverá oferecer uma experiência simples para enviar um arquivo, convertê-lo e baixar o resultado.

O desenvolvimento será feito com Python e Django no back-end e HTML, CSS e JavaScript no front-end.

## 2. Usuários esperados

A aplicação é destinada a pessoas que precisam converter documentos, como estudantes e usuários domésticos ou profissionais.

Visitantes podem conhecer as ferramentas; para processar arquivos, precisam criar conta e entrar. O processamento permanece gratuito. Não há histórico de arquivos no MVP.

No MVP, o cadastro solicita nome, e-mail e senha. O login utiliza e-mail e senha. A confirmação de e-mail e a recuperação de senha ainda serão avaliadas para versões futuras.

## 3. Objetivos

- Oferecer conversões úteis em uma aplicação web.
- Começar com um conjunto pequeno de funcionalidades e ampliá-lo em etapas.
- Utilizar ferramentas gratuitas para o projeto e, preferencialmente, de código aberto.
- Tratar arquivos enviados com cuidado e limitar o consumo de recursos.
- Documentar as limitações das conversões para não prometer fidelidade que as ferramentas não garantem.

## 4. Escopo do MVP

O MVP implementado inclui:

- Cadastro e login para acessar o editor DOCX.
- Página inicial e páginas das ferramentas acessíveis a visitantes; POSTs que processam arquivos exigem autenticação e CSRF.
- PDF → PNG/JPG e PNG/JPG → PDF.
- PDF → DOCX em modo visual ou extração de texto aproximada.
- DOCX → PDF com recusa de elementos não suportados.
- Editor DOCX básico para texto, títulos, listas e tabelas convertidas em texto.
- Juntar PDFs, extrair páginas, excluir páginas e reordenar páginas por numeração.
- Proteger PDF com senha de abertura criptografada.
- Limite de 15 MB por arquivo enviado.
- PDF limitado a 15 páginas e 25 milhões de pixels por página na renderização.
- Uma imagem PNG ou JPG por página; PDF com várias páginas retorna ZIP.
- Recusa inicial de PDFs protegidos por senha.
- Mensagens compreensíveis quando o arquivo for inválido ou a conversão falhar.

O editor DOCX não preserva imagens, comentários, colunas ou formatação avançada. O projeto não possui histórico nem armazenamento permanente de documentos.

## 5. Escopo futuro

Ainda não implementados:

- Conversões entre PDF e Excel (`.xlsx`).
- Conversões entre PDF e PowerPoint (`.pptx`).
- OCR para PDFs digitalizados.
- Compressão, edição e assinatura de PDF.
- Proteção e desbloqueio de PDFs com senha.
- Confirmação de e-mail, recuperação de senha e outras funções que venham a ser aprovadas.

PDF para Word é uma conversão de melhor esforço. O modo visual mantém a aparência como imagem, sem texto editável; a extração editável não promete reproduzir o layout original.

## 6. Limitações conhecidas
## 6. Limitações conhecidas

- PDFs danificados, vazios, protegidos por senha ou incompatíveis poderão ser recusados.
- A qualidade de conversão dependerá do arquivo de origem e das ferramentas selecionadas.
- O limite de 15 MiB não garante que todos os documentos dentro desse tamanho possam ser processados: o protótipo também limita PDF a 15 páginas e cada página a 25 milhões de pixels, renderizada em 150 DPI.
- A política de retenção de resultados em uma implantação pública ainda será definida.

## 7. Decisões ainda pendentes

- Se haverá confirmação de e-mail e recuperação de senha no MVP.
- Se a conversão de várias imagens PNG em um único PDF fará parte do MVP.
- Por quanto tempo arquivos convertidos ficarão disponíveis em produção.
- Limites de tempo, memória e concorrência para a hospedagem escolhida.

## 8. Estado do produto

O projeto implementa cadastro/login, conversões gratuitas PDF ↔ PNG/JPG e PDF ↔ DOCX, organização de páginas PDF e proteção com senha de abertura; o processamento dessas ferramentas exige login. Também oferece edição básica de DOCX protegida por conta. O editor não preserva imagens nem formatação avançada. O MVP não possui histórico, OCR, conversão para Excel/PowerPoint, compressão, edição ou assinatura de PDF. A preparação para produção permanece pendente.
