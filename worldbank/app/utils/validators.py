from typing import List
from datetime import date

def validate_countries(countries: List[str], max_count: int = 10):
    if len(countries) > max_count:
        raise ValueError(f"Máximo de {max_count} países permitido")
    # Poderia verificar se os códigos existem, mas é opcional
    return True

def validate_date_range(start: date, end: date):
    if start > end:
        raise ValueError("Data inicial deve ser anterior à data final")
    if start.year < 1960 or end.year > 2025:
        raise ValueError("Anos devem estar entre 1960 e 2025")
    return True