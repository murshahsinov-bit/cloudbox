from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_migrate import Migrate
from .config import Config

db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = 'auth.login'
login_manager.login_message_category = 'info'
migrate = Migrate()

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)

    from app.routes.main import main
    from app.routes.auth import auth
    from app.routes.file import file_bp
    from app.routes.notes import notes_bp
    from app.routes.alice import alice_bp          # <-- импорт навыка Алисы
    from app.api.file_api import api_bp
    from app.api.notes_api import notes_api_bp

    app.register_blueprint(main)
    app.register_blueprint(auth, url_prefix='/auth')
    app.register_blueprint(file_bp, url_prefix='/file')
    app.register_blueprint(notes_bp, url_prefix='/notes')
    app.register_blueprint(alice_bp)               # <-- регистрация (маршрут /alice)
    app.register_blueprint(api_bp, url_prefix='/api')
    app.register_blueprint(notes_api_bp, url_prefix='/api')

    import os
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    # Автоматическое создание таблиц, если их ещё нет
    from . import models
    with app.app_context():
        db.create_all()

    return app