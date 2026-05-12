import requests
from flask import current_app


def get_map_image_url(lon, lat):
    api_key = current_app.config.get('YANDEX_STATIC_MAPS_API_KEY')
    if not api_key:
        return None
    base_url = "https://static-maps.yandex.ru/v1"
    params = {
        "ll": f"{lon},{lat}",
        "spn": "0.005,0.005",
        "l": "map",
        "pt": f"{lon},{lat},pm2dgl",
        "apikey": api_key,
    }
    try:
        response = requests.get(base_url, params=params, timeout=5)
        response.raise_for_status()
        return response.url
    except requests.RequestException:
        return None