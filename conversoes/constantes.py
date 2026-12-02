TIPOS_CONVERSAO = (
    ('pdf_para_png', 'PDF para PNG'),
    ('png_para_pdf', 'PNG para PDF'),
)

TIPOS_CONVERSAO_PERMITIDOS = frozenset(tipo for tipo, _ in TIPOS_CONVERSAO)
