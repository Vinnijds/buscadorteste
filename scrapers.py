# scrapers.py
"""
Módulo com todas as funções de scraping.
Cada função é responsável por um site específico.
"""

import requests
from bs4 import BeautifulSoup
import logging
import re
from urllib.parse import quote_plus

# --- Funções Auxiliares ---

def get_soup(url, headers):
    """
    Função auxiliar para fazer requisições e tratar erros.
    (Versão limpa, sem debug)
    """
    try:
        r = requests.get(url, headers=headers, timeout=15)
        r.raise_for_status() # Levanta um erro para códigos HTTP 4xx ou 5xx
        return BeautifulSoup(r.text, "lxml")
    except requests.exceptions.RequestException as e:
        logging.warning(f"Erro ao acessar {url}: {e}")
        return None

# --- Scrapers por Site (COM SELETORES CORRIGIDOS) ---

def busca_amazon(query, base_url, headers, num_pagina=1):
    results = []
    q = quote_plus(query)
    url = f"{base_url}/s?k={q}&page={num_pagina}"
    
    soup = get_soup(url, headers)
    if not soup:
        return results

    # SELETOR CORRIGIDO (baseado no HTML de 29/10/2025)
    items = soup.select('div[cel_widget_id^="MAIN-SEARCH_RESULTS-"]')
    logging.info(f"[Amazon] Seletor principal encontrou {len(items)} itens.")

    for it in items[:5]: 
        # SELETOR CORRIGIDO para Título e Link
        title_tag = it.select_one("h2.a-size-base-plus")
        title = title_tag.get_text(strip=True) if title_tag else "N/A"
        
        link_tag = it.select_one("a.a-link-normal.s-line-clamp-4")
        link = "https://www.amazon.com.br" + link_tag["href"] if link_tag and link_tag.get("href") else "N/A"
        
        # Lógica de preço (do script original, que ainda funciona)
        price_whole = it.select_one(".a-price-whole")
        price_fraction = it.select_one(".a-price-fraction")
        
        if price_whole:
            price = price_whole.get_text(strip=True)
            if price_fraction:
                if price.endswith(','):
                     price += price_fraction.get_text(strip=True)
                else:
                     price += "," + price_fraction.get_text(strip=True)
            price = "R$ " + price
        else:
            price_span = it.select_one(".a-offscreen") # Fallback
            price = price_span.get_text(strip=True) if price_span else "N/A"

        # Filtro para ignorar "Flat para" e outros acessórios
        if "N/A" not in [title, link, price] and "Flat para" not in title:
            results.append({
                "site": "Amazon", 
                "query": query, 
                "title": title, 
                "price": price, 
                "link": link
            })
    return results

def busca_mercadolivre(query, base_url, headers, num_pagina=1):
    results = []
    q = quote_plus(query).replace("+", "-")
    offset = 1 + ( (num_pagina - 1) * 50 ) 
    url = f"{base_url}/{q}_Desde_{offset}"

    soup = get_soup(url, headers)
    if not soup:
        return results

    # SELETOR CORRIGIDO (baseado no HTML de 29/10/2025)
    items = soup.select("div.andes-card.poly-card")
    logging.info(f"[MercadoLivre] Seletor principal encontrou {len(items)} itens.")
    
    for it in items[:5]: 
        # SELETOR CORRIGIDO para Título e Link
        title_tag = it.select_one("a.poly-component__title")
        title = title_tag.get_text(strip=True) if title_tag else "N/A"
        link = title_tag["href"] if title_tag and title_tag.get("href") else "N/A"
        
        # SELETOR CORRIGIDO para Preço
        symbol_tag = it.select_one("span.andes-money-amount__currency-symbol")
        fraction_tag = it.select_one("span.andes-money-amount__fraction")

        if symbol_tag and fraction_tag:
            price = f"{symbol_tag.get_text(strip=True)} {fraction_tag.get_text(strip=True)}"
        else:
            price = "N/A"

        if "N/A" not in [title, link, price]:
            results.append({
                "site": "MercadoLivre", 
                "query": query, 
                "title": title, 
                "price": price, 
                "link": link
            })
    return results

# Mapeamento de funções para facilitar a chamada no main
SCRAPER_FUNCTIONS = {
    "amazon": busca_amazon,
    "mercadolivre": busca_mercadolivre,
}