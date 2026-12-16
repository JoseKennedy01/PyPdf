# Execução local — PyPdf

## Requisitos

- Windows com Python 3.14 disponível pelo Python Launcher (`py`).
- PowerShell aberto na pasta do repositório.

## Preparar o ambiente

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

O ambiente virtual `.venv` é local e está ignorado pelo Git. `requirements.txt` fixa as versões instaladas e aprovadas de Django, pypdfium2 e Pillow.

## Banco de desenvolvimento

```powershell
.\.venv\Scripts\python.exe manage.py migrate
```

O projeto usa SQLite local no arquivo `db.sqlite3`, também ignorado pelo Git. Para criar uma conta administrativa:

```powershell
.\.venv\Scripts\python.exe manage.py createsuperuser
```

O Django solicitará e-mail, nome e senha. A administração fica em `/admin/`.

## Executar e verificar

```powershell
.\.venv\Scripts\python.exe manage.py runserver
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py test contas conversoes
```

O código inclui páginas públicas de início e ferramentas, seis conversões, operações para organizar e proteger PDFs, além do editor DOCX básico. Os POSTs que processam arquivos exigem login e CSRF; o editor também requer autenticação. Os resultados são retornados como download direto. Isso descreve este checkout e não confirma o estado de outras branches ou da `main`.

## Limites iniciais do MVP

- Tamanho máximo por arquivo: 15 MiB (15 × 1024 × 1024 bytes).
- Tamanho máximo combinado na organização de PDFs: 30 MiB.
- DOCX de entrada: até 100 MiB descompactados e 5.000 componentes ZIP.
- Editor DOCX: até 5.000 blocos no documento exportado.
- Tamanho máximo configurado para arquivos de saída: 200 MiB.
- PDF → PNG: no máximo 15 páginas.
- Renderização: 150 DPI, com máximo de 25 milhões de pixels por página.
- PDF protegido por senha: rejeitado.
- Arquivos de entrada não são guardados como mídia pública; o resultado é entregue como download temporário.

Os limites acima são configurações de protótipo, não uma garantia de capacidade de produção. O proxy/servidor ainda precisa limitar o corpo total da requisição (incluindo cabeçalhos multipart); controle de concorrência, rate limit distribuído, timeout isolado para PDFium/pypdf e limpeza após encerramento abrupto dependem da infraestrutura escolhida. Devem ser reavaliados com medições e hospedagem definidas.

## Configuração por ambiente

O modo local usa `DEBUG=true` e a chave de desenvolvimento apenas quando `DJANGO_DEBUG` não foi definido. Em produção, defina uma chave secreta própria; o Django recusa iniciar com `DJANGO_DEBUG=false` sem `DJANGO_SECRET_KEY`.

Variáveis disponíveis:

- `DJANGO_DEBUG`: `true` somente em desenvolvimento; use `false` em produção.
- `DJANGO_SECRET_KEY`: segredo forte e exclusivo da implantação.
- `DJANGO_ALLOWED_HOSTS`: hosts separados por vírgula, sem esquema, por exemplo `pypdf.exemplo.com`.
- `DJANGO_CSRF_TRUSTED_ORIGINS`: origens confiáveis com esquema, por exemplo `https://pypdf.exemplo.com`.

Com `DJANGO_DEBUG=false`, cookies de sessão/CSRF ficam seguros e o redirecionamento HTTPS é ativado. O servidor ou proxy de produção precisa servir HTTPS corretamente. `STATIC_ROOT` está configurado para `collectstatic`; o modo de servir arquivos estáticos ainda depende da hospedagem escolhida.

Não versionar `.env`, tokens ou senhas. Antes de publicar, revisar também proxy para limites de corpo, rate limit, concorrência, banco de produção, e-mail e limpeza de arquivos temporários.

Referência: [checklist de implantação do Django](https://docs.djangoproject.com/en/6.1/howto/deployment/checklist/).
