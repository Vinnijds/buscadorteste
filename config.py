# config.py
"""
Arquivo de configuração.
Armazena constantes, URLs base, modelos e headers.
"""

# Lista de modelos a monitorar.
MODELOS = [
    "asus vivobook 15",
    "lenovo ideapad 3",
    "acer nitro 5",
    "dell inspiron 15",
    "macbook"
]

# Arquivo de saída
OUTPUT_FILE = "resultados.csv"

# Número de páginas de resultados a buscar por site (Resolve item 5)
PAGINAS_A_BUSCAR = 2

# Delay aleatório (em segundos) entre requisições (Resolve item 3)
DELAY_MIN = 3.0
DELAY_MAX = 7.0

# Lista de User-Agents para rotação (Resolve item 3)
# Pegue mais em: https://www.whatismybrowser.com/guides/the-latest-user-agent/
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/117.0.0.0 Safari/537.36"
]

# URLs base para as buscas
URLS_BASE = {
    "amazon": "https://www.amazon.com.br",
    "mercadolivre": "https://lista.mercadolivre.com.br",
    "kabum": "https://www.kabum.com.br",
    "pichau": "https://www.pichau.com.br",
    "magalu": "https://www.magazineluiza.com.br"
}
