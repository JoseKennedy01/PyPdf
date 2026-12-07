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

A experiência pública do conversor e o retorno seguro após login/cadastro estão integrados à `main`. O GET `/conversor/` é público; o POST exige autenticação e CSRF. As dependências de conversão instaladas estão fixadas em `requirements.txt`. A suíte atual tem 23 testes automatizados; consulte [estratégia de testes](09_testes.md) para cobertura e lacunas conhecidas.

## Limites iniciais do MVP

- Tamanho máximo por arquivo: 15 MiB (15 × 1024 × 1024 bytes).
- PDF → PNG: no máximo 15 páginas.
- Renderização: 150 DPI, com máximo de 25 milhões de pixels por página.
- PDF protegido por senha: rejeitado.
- Arquivos de entrada não são guardados como mídia pública; o resultado é entregue como download temporário.

Os limites de páginas e pixels são configurações de protótipo, não uma garantia de capacidade de produção. Devem ser reavaliados com medições e hospedagem definidas.

## Configuração segura

Não reutilizar segredo local em produção; não versionar `.env`, tokens ou senhas; `DEBUG` deve ficar ativo somente localmente; revisar `ALLOWED_HOSTS`, HTTPS e cookies antes da implantação.

Referência: [checklist de implantação do Django](https://docs.djangoproject.com/en/6.1/howto/deployment/checklist/).
