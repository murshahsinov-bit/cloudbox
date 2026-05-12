import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'yandexlyceum-secret-key')
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL', 'sqlite:///cloudbox.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = os.path.join(os.path.abspath(os.path.dirname(__file__)), '..', 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024
    ALLOWED_EXTENSIONS = {'txt', 'pdf', 'png', 'jpg', 'jpeg', 'gif', 'doc', 'docx', 'xls', 'xlsx', 'zip'}

    YANDEX_GEOCODER_API_KEY = '8013b162-6b42-4997-9691-77b7074026e0'
    YANDEX_STATIC_MAPS_API_KEY = 'f3a0fe3a-b07e-4840-a1da-06f18b2ddf13'