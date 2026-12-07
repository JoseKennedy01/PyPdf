## 1. Propósito

O PyPdf será uma aplicação web para conversão de documentos. O produto deverá oferecer uma experiência simples para enviar um arquivo, convertê-lo e baixar o resultado.

O desenvolvimento será feito com Python e Django no back-end e HTML, CSS e JavaScript no front-end.

## 2. Usuários esperados

A aplicação é destinada a pessoas que precisam converter documentos, como estudantes e usuários domésticos ou profissionais.

Visitantes podem conhecer e abrir o conversor sem cadastro. Executar uma conversão exige cadastro e login; não haverá processamento anônimo no MVP.

No MVP, o cadastro solicita nome, e-mail e senha. O login utiliza e-mail e senha. A confirmação de e-mail e a recuperação de senha ainda serão avaliadas para versões futuras.

## 3. Objetivos

- Oferecer conversões úteis em uma aplicação web.
- Começar com um conjunto pequeno de funcionalidades e ampliá-lo em etapas.
- Utilizar ferramentas gratuitas para o projeto e, preferencialmente, de código aberto.
- Tratar arquivos enviados com cuidado e limitar o consumo de recursos.
- Documentar as limitações das conversões para não prometer fidelidade que as ferramentas não garantem.

## 4. Escopo do MVP

O MVP atual inclui:

- Cadastro e login obrigatórios para executar conversões.
- Página inicial e GET do conversor acessíveis a visitantes; POST protegido por autenticação e CSRF.
- Conversão de PDF para PNG e de PNG para PDF.
- Conversão de PDF para DOCX em modo visual (páginas como imagens) ou extração de texto editável aproximada.
- Conversão de DOCX para PDF, recusando conteúdo que o renderizador não suporta.
- Edição básica de títulos, parágrafos e texto de tabelas em DOCX, sem armazenamento permanente.
- Limite de 15 MiB por arquivo, máximo de 15 páginas para PDFs e limite de pixels por página.
- Uma imagem PNG independente por página; download em ZIP para PDFs multipágina.
- Recusa de PDFs protegidos por senha e mensagens compreensíveis para erros de arquivo/conversão.

## 5. Escopo futuro

Permanecem fora do MVP atual:

- Conversões entre PDF e Excel (`.xlsx`).
- OCR para PDFs digitalizados.
- Bloqueio e desbloqueio de PDFs com senha.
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

O Back-end atual implementa autenticação, acesso público à interface do conversor com execução autenticada, conversões PDF/PNG e PDF/Word e edição básica de DOCX. Excel, OCR e bloqueio/desbloqueio de PDF permanecem fora do MVP.
