TIPOS_CONVERSAO = (
    ('pdf_para_png', 'PDF para PNG'),
    ('pdf_para_jpg', 'PDF para JPG'),
    ('png_para_pdf', 'PNG para PDF'),
    ('jpg_para_pdf', 'JPG para PDF'),
    ('pdf_para_word', 'PDF para Word'),
    ('word_para_pdf', 'Word para PDF'),
)

TIPOS_CONVERSAO_PERMITIDOS = frozenset(tipo for tipo, _ in TIPOS_CONVERSAO)
