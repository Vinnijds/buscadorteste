# processing.py
"""
Funções de processamento de dados.
Inclui extração de especificações (regex) e salvamento em CSV.
"""
import re
import csv
import os
import logging

# --- Item 1 & 6: Extração de Specs (Regex) ---
# Esta é a parte mais complexa e "frágil". Títulos são inconsistentes.
# Vamos criar padrões de regex para cada componente.

# Padrões de Regex (podem e devem ser melhorados com o tempo)
REGEX_SPECS = {
    "processador": re.compile(
        r"(i[3579]|ryzen\s*[3579])(\s*-\s*\w+)?", re.I
    ),
    "ram": re.compile(
        r"(\d+)\s*(GB|G)\s*(DE\s*)?(RAM)?", re.I
    ),
    "armazenamento": re.compile(
        r"(\d+)\s*(GB|TB)\s*(SSD|HD)?", re.I
    ),
    "gpu": re.compile(
        r"(RTX|GTX|Radeon|Iris\s*Xe|UHD\s*Graphics|AMD\s*Radeon)", re.I
    ),
    "tela": re.compile(
        r"(\d{2}\.?\d?)\s*(''|polegadas|pol)", re.I
    )
}

def extrai_specs(titulo):
    """
    Tenta extrair especificações detalhadas de um título de produto.
    (Resolve Itens 1 e 6)
    """
    specs = {
        "processador": "N/A",
        "ram": "N/A",
        "armazenamento": "N/A",
        "gpu": "N/A",
        "tela": "N/A"
    }
    
    # Processador
    match = REGEX_SPECS["processador"].search(titulo)
    if match:
        specs["processador"] = match.group(0).strip().upper()

    # RAM
    # Precisamos de um loop para achar a RAM e não o armazenamento (ex: 512GB SSD 16GB RAM)
    for match in REGEX_SPECS["ram"].finditer(titulo):
        if "RAM" in match.group(0).upper():
            specs["ram"] = f"{match.group(1)}GB"
            break
    if specs["ram"] == "N/A": # Fallback se "RAM" não estiver escrito
        match = re.search(r"(\d+)(gb|g)\b(?!.*\b(ssd|hd)\b)", titulo, re.I)
        if match:
             specs["ram"] = f"{match.group(1)}GB"

    # Armazenamento
    match = REGEX_SPECS["armazenamento"].search(titulo)
    if match:
        specs["armazenamento"] = f"{match.group(1)}{match.group(2).upper()}"
        if match.group(3):
            specs["armazenamento"] += f" {match.group(3).upper()}"

    # GPU
    match = REGEX_SPECS["gpu"].search(titulo)
    if match:
        specs["gpu"] = match.group(1).strip().upper()

    # Tela
    match = REGEX_SPECS["tela"].search(titulo)
    if match:
        specs["tela"] = f"{match.group(1)}\""

    return specs


# --- Item 2: Salvamento Eficiente de CSV ---

def salva_csv(dados_lista, filepath):
    """
    Salva uma lista de dicionários em um arquivo CSV.
    Usa 'a' (append) e DictWriter para eficiência.
    (Resolve Item 2)
    """
    if not dados_lista:
        logging.warning("Nenhum dado para salvar.")
        return

    # Define os cabeçalhos (baseado no primeiro item, garantindo todas as chaves)
    fieldnames = [
        "data_hora", "site", "modelo_busca", "titulo", "preco",
        "processador", "ram", "armazenamento", "gpu", "tela", "link"
    ]
    
    # Verifica se o arquivo é novo para escrever o cabeçalho
    file_exists = os.path.isfile(filepath)

    try:
        with open(filepath, 'a', newline='', encoding='utf-8') as f:
            # Usamos DictWriter para mapear dicionários para colunas
            writer = csv.DictWriter(f, fieldnames=fieldnames, delimiter=';')

            if not file_exists:
                writer.writeheader()  # Escreve o cabeçalho só se o arquivo for novo

            for linha in dados_lista:
                # Garante que apenas as colunas definidas em fieldnames sejam escritas
                # e que não falte nenhuma (preenche com 'N/A')
                linha_filtrada = {key: linha.get(key, 'N/A') for key in fieldnames}
                writer.writerow(linha_filtrada)
        
        logging.info(f"{len(dados_lista)} resultados salvos em {filepath}")

    except Exception as e:
        logging.error(f"Erro ao salvar CSV: {e}")