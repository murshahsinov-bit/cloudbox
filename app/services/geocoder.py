import requests
from flask import current_app


def get_coordinates(address):
    api_key = current_app.config.get('YANDEX_GEOCODER_API_KEY')
    if not api_key:
        return None
    base_url = "https://geocode-maps.yandex.ru/1.x/"
    params = {
        "apikey": api_key,
        "geocode": address,
        "format": "json"
    }
    try:
        response = requests.get(base_url, params=params, timeout=5)
        response.raise_for_status()
        data = response.json()
        geo_objects = data["response"]["GeoObjectCollection"]["featureMember"]
        if not geo_objects:
            return None
        pos = geo_objects[0]["GeoObject"]["Point"]["pos"]
        lon, lat = map(float, pos.split())
        return lon, lat
    except (requests.RequestException, KeyError, ValueError):
        return None