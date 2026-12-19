# Conversões — PyPdf

## Escopo do MVP

Aprovado:
- PDF → PNG.
- PDF → JPG.
- PNG → PDF.
- JPG → PDF.
- PDF → Word (DOCX), com modo visual ou texto extraído.
- Word (DOCX) → PDF com o renderizador Oxi em modo estrito.
- Editor de texto para DOCX, com exportação de uma nova cópia.
- Juntar PDFs, dividir em um PDF por página (ZIP), extrair páginas, excluir páginas e reordenar páginas por sequência numérica. A interface atual seleciona a sequência por texto, sem miniaturas ou arrastar e soltar.
- Proteger PDF com senha de abertura usando criptografia AES-256; a senha não é persistida.
- Cadastro/login com e-mail e senha.
- Limite de 15 MB por arquivo.
- Uma imagem PNG ou JPG por página de PDF.
- ZIP quando a saída tiver várias imagens.
- Recusa de PDFs de entrada que já estejam protegidos por senha. A ferramenta dedicada pode proteger PDFs sem senha.

As conversões e o editor estão integrados ao front-end e ao back-end do projeto.

## Operações e tecnologias candidatas

| Operação | Entrada e resultado | Tratamento | Recomendação de protótipo |
|---|---|---|---|
| PDF → PNG | PDF sem senha até 15 MB e 15 páginas; uma imagem por página | PNG direto para uma página; ZIP para várias | pypdfium2, 150 DPI, máximo de 25 milhões de pixels por página |
| PDF → JPG | PDF sem senha até 15 MB e 15 páginas; uma imagem por página | JPG direto para uma página; ZIP para várias | pypdfium2 + Pillow, 150 DPI, qualidade JPG 90, máximo de 25 milhões de pixels por página |
| PNG → PDF | Um PNG até 15 MB e 25 milhões de pixels; PDF de uma página | Pillow grava imagem RGB em PDF | Pillow |
| JPG → PDF | Um JPG até 15 MB e 25 milhões de pixels; PDF de uma página | Pillow grava imagem RGB em PDF | Pillow |
| Proteger PDF | Um PDF sem senha até 15 MB e 15 páginas; senha com 8 a 128 caracteres | Gera cópia criptografada AES-256; perder a senha pode impedir acesso | pypdf 7.3.1 + cryptography já fixado no ambiente |
| Organizar páginas | Juntar até 10 PDFs (cada um até 15 MB), dividir, extrair/excluir/reordenar páginas | Mantém as páginas existentes; divisão gera um ZIP com um PDF por página; operações com uma entrada usam seleção como `1,3-5`; máximo combinado de 30 MB e 15 páginas | pypdf 7.3.1 |
| PDF → DOCX | PDF; página como imagem ou texto editável | Modo visual renderiza uma imagem de alta resolução por página; modo texto extrai texto selecionável com layout aproximado | pypdfium2 + python-docx; pdfplumber para modo editável |
| DOCX → PDF | DOCX para PDF | Oxi converte em modo estrito; conteúdo não suportado interrompe o fluxo em vez de gerar arquivo parcial. Fontes alternativas podem mudar os desenhos dos glifos | Pacote Python `oxidocs` (núcleo Oxi MPL-2.0, em beta) |
| PDF → XLSX (futuro) | PDF com tabelas para planilha | Scans exigem OCR; conferir células | Camelot + openpyxl; pdfplumber alternativa |
| XLSX → PDF (futuro) | Planilha para PDF | Conferir impressão, fórmulas, gráficos e fontes | LibreOffice isolado |
| OCR (futuro) | PDF digitalizado para PDF pesquisável/texto | Acurácia varia por idioma e scan | OCRmyPDF + Tesseract; não converte sozinho para DOCX/XLSX |

## Regras para as saídas do MVP

- Cada página PDF gera exatamente um PNG.
- Cada página PDF gera exatamente um JPG quando essa opção é escolhida.
- PDF de uma página retorna a imagem escolhida diretamente; PDF com várias páginas retorna ZIP.
- PNG/JPG gera PDF de uma página no MVP.
- ZIP tem nomes neutros controlados pela aplicação, sem pastas enviadas pelo usuário.
- Resultados PNG, JPG, PDF e DOCX respeitam o teto configurado de 200 MiB; ZIPs são verificados pelo tamanho compactado produzido.
- Arquivo inválido ou resultado parcial nunca é apresentado como sucesso.
- PDFs protegidos de entrada são recusados nas conversões e na ferramenta de proteção; a operação dedicada aceita PDFs sem senha e aplica AES-256.
- Operações de páginas não rasterizam o conteúdo e não alteram os arquivos de entrada.

## Qualidade

PDF → PNG/JPG é renderização, não extração de texto. DPI alto melhora definição, mas aumenta CPU, memória e saída. O protótipo usa 150 DPI e 15 páginas; JPG usa qualidade 90. Esses valores devem ser medidos com amostras e ajustados antes de aprovação pública.

PDF → Word/Excel varia com o documento. PDFs com texto selecionável são necessários para a extração atual; scans exigem OCR. O modo de texto do PDF → DOCX gera parágrafos a partir das linhas extraídas e mantém quebras entre páginas; páginas sem texto não geram parágrafos. Caracteres dependem do mapeamento de fontes presente no PDF. Não prometer OCR, layout idêntico ou reconstrução perfeita; validar com amostras e permitir revisão manual.

O editor DOCX carrega parágrafos, títulos e texto de tabelas para uma área editável no navegador. Negrito, itálico, sublinhado, títulos e listas podem ser exportados. Imagens, comentários, colunas e formatação avançada do arquivo de origem não são preservados. O documento não fica salvo na conta; não há colaboração em tempo real.

O pacote `oxidocs` inclui o mecanismo de conversão dentro do ambiente virtual; não requer instalar LibreOffice no sistema. A versão fixada está em beta, e a documentação do projeto informa que o desenho dos glifos pode diferir do Word. A opção PDF → Word visual rasteriza páginas a até 300 DPI dentro do limite de pixels, portanto mantém a aparência mas não torna o texto editável.

## Casos para testes futuros

- PDF de 1 página e várias páginas.
- PNG/JPG válidos com diferentes dimensões e modos de cor.
- Arquivos vazios, truncados, corrompidos, protegidos e extensão falsa.
- Abaixo, no limite e acima de 15 MB.
- Timeout, falha parcial e conversor ausente.
- Página gigante ou excesso de páginas.
- Tentativa de usuário obter resultado de outra conta.
- Nome original com caracteres especiais e tentativas de Path Traversal.

## Fontes

- [pypdfium2](https://github.com/pypdfium2-team/pypdfium2)
- [Pillow: escrita de PDF](https://pillow.readthedocs.io/en/stable/handbook/image-file-formats.html)
- [pdfplumber: extração e limites](https://github.com/jsvine/pdfplumber)
- [Camelot](https://github.com/camelot-dev/camelot)
- [OCRmyPDF: componentes](https://ocrmypdf.readthedocs.io/en/latest/installation.html)
