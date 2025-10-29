#!/usr/bin/env python3
# main.py
"""
Monitor de Preços de Notebooks - Versão Refatorada

Orquestrador principal:
1. Configura o logging (Item 8)
2. Itera pelos modelos e páginas (Item 5)
3. Chama os scrapers de forma modular (Item 4)
4. Implementa delays aleatórios (Item 3)
5. Rotação de User-Agent (Item 3)
6. Coleta os dados, processa (extrai specs) e salva no CSV.
"""

import time
import datetime
import logging
import random
import config  # Importa o config.py
import processing # Importa o processing.py
from scrapers import SCRAPER_FUNCTIONS # Importa do scrapers.py

# --- Item 8: Configuração do Logging ---
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("monitor.log", mode='w', encoding='utf-8'), # Salva em arquivo
        logging.StreamHandler() # Mostra no console
    ]
)

# ---------------- Funções ----------------
def timestamp():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

# ---------------- Main ----------------
def main():
    logging.info("Iniciando o monitoramento...")
    inicio_total = time.time()
    todos_os_resultados = []
    ts = timestamp()

    for modelo in config.MODELOS:
        logging.info(f"--- Buscando modelo: {modelo} ---")
        
        for nome_site, func_scraper in SCRAPER_FUNCTIONS.items():
            base_url = config.URLS_BASE[nome_site]
            
            for pagina in range(1, config.PAGINAS_A_BUSCAR + 1):
                logging.info(f"Buscando em [{nome_site.upper()}] - Página {pagina}...")

                # Item 3: Rotação de User-Agent
                headers = {"User-Agent": random.choice(config.USER_AGENTS)}
                
                # Chama a função de scraper (ex: busca_amazon)
                try:
                    resultados_pagina = func_scraper(modelo, base_url, headers, num_pagina=pagina)
                    
                    for res in resultados_pagina:
                        # Item 1: Processa as specs
                        specs = processing.extrai_specs(res['title'])
                        
                        # Monta o dicionário completo
                        dados_completos = {
                            "data_hora": ts,
                            "site": res['site'],
                            "modelo_busca": res['query'],
                            "titulo": res['title'],
                            "preco": res['price'],
                            "link": res['link'],
                            **specs # Adiciona as chaves de specs (processador, ram, etc.)
                        }
                        todos_os_resultados.append(dados_completos)
                    
                    logging.info(f"Encontrados {len(resultados_pagina)} resultados para {modelo} em {nome_site} (Pág {pagina})")

                    # Item 3: Delay aleatório entre CADA requisição
                    delay = random.uniform(config.DELAY_MIN, config.DELAY_MAX)
                    logging.info(f"Aguardando {delay:.2f} segundos...")
                    time.sleep(delay)

                except Exception as e:
                    logging.error(f"Erro ao buscar em {nome_site}: {e}")
                    continue # Pula para o próximo site/página

    logging.info(f"Busca concluída. Total de {len(todos_os_resultados)} resultados encontrados.")

    # Item 2: Salva TUDO no CSV de uma vez no final
    if todos_os_resultados:
        processing.salva_csv(todos_os_resultados, config.OUTPUT_FILE)
    
    fim_total = time.time()
    logging.info(f"Processo concluído. Tempo total: {(fim_total - inicio_total):.2f} segundos.")


# ---------------- Run ----------------
if __name__ == "__main__":
    main()