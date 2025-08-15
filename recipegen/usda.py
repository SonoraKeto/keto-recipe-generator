from __future__ import annotations
from typing import Optional, Dict
import os, requests

FDC_SEARCH = "https://api.nal.usda.gov/fdc/v1/foods/search"

def read_api_key() -> Optional[str]:
    key = os.environ.get('USDA_API_KEY')
    if key: return key.strip()
    try:
        with open('data/usda_api_key.txt','r') as f:
            return f.read().strip()
    except FileNotFoundError:
        return None

def search_per100g(query: str, api_key: Optional[str]=None) -> Optional[Dict[str, float]]:
    key = api_key or read_api_key()
    if not key: return None
    r = requests.get(FDC_SEARCH, params={'api_key': key, 'query': query, 'pageSize': 1})
    if r.status_code != 200:
        return None
    js = r.json()
    foods = js.get('foods') or []
    if not foods: return None
    f = foods[0]
    per100 = {'calories': None, 'fat_g': None, 'carbs_g': None, 'fiber_g': None, 'protein_g': None}
    for n in f.get('foodNutrients', []):
        nm = (n.get('nutrientName') or '').lower()
        val = n.get('value')
        if val is None: continue
        if 'energy' in nm and 'kcal' in nm: per100['calories'] = val
        elif 'protein' in nm: per100['protein_g'] = val
        elif 'carbohydrate' in nm and 'by difference' in nm: per100['carbs_g'] = val
        elif 'fiber' in nm: per100['fiber_g'] = val
        elif 'total lipid' in nm: per100['fat_g'] = val
    return per100
