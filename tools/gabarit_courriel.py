"""Constantes de mise en forme des courriels du CIAP (couleurs, polices)."""
import html
SITE = 'https://ciapphilo.org'
GRIS, OCRE, DOUX, PERLE, ROUGE, INK, TXT, MUTED, LINE = '#626262', '#DA9919', '#F4CE76', '#F4F4F2', '#B52B20', '#2B2B2B', '#3F3F3F', '#6B6B6B', '#E2E2DE'
SERIF = "Georgia,'Times New Roman',serif"
SANS = "Lato,Arial,Helvetica,sans-serif"

def e(s): return html.escape(s or '', quote=True)
