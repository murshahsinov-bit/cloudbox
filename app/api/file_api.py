from flask import Blueprint, request, current_app, jsonify
from flask_restful import Api, Resource, abort
from werkzeug.security import check_password_hash
from functools import wraps
from app import db
from app.models import User, File
from app.utils import allowed_file, generate_unique_filename
import os
import uuid

api_bp = Blueprint('api_bp', __name__)
api = Api(api_bp)


def authenticate():
    auth = request.authorization
    if not auth or not auth.username or not auth.password:
        return None
    user = User.query.filter_by(email=auth.username).first()
    if user and check_password_hash(user.password_hash, auth.password):
        return user
    return None


def login_required_api(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        user = authenticate()
        if not user:
            abort(401, message="Требуется авторизация")
        return f(user, *args, **kwargs)

    return decorated


class FileListAPI(Resource):
    @login_required_api
    def get(self, user):
        files = File.query.filter_by(user_id=user.id).all()
        result = [
            {
                "id": f.id,
                "original_name": f.original_name,
                "size": f.size,
                "upload_date": f.upload_date.isoformat(),
                "is_public": f.is_public,
            }
            for f in files
        ]
        return {"files": result}


class FileUploadAPI(Resource):
    @login_required_api
    def post(self, user):
        if "file" not in request.files:
            abort(400, message="Нет файла в запросе")
        f = request.files["file"]
        if f.filename == "":
            abort(400, message="Имя файла не указано")
        if not allowed_file(f.filename):
            abort(400, message="Запрещённый тип файла")
        original_name = f.filename
        unique_name = generate_unique_filename(original_name)
        path = os.path.join(current_app.config["UPLOAD_FOLDER"], unique_name)
        f.save(path)
        size = os.path.getsize(path)
        file_rec = File(
            filename=unique_name,
            original_name=original_name,
            size=size,
            user_id=user.id,
        )
        db.session.add(file_rec)
        db.session.commit()
        return {"message": "Файл загружен", "file_id": file_rec.id}


class FileDetailAPI(Resource):
    @login_required_api
    def delete(self, user, file_id):
        file = File.query.get_or_404(file_id)
        if file.user_id != user.id:
            abort(403, message="Недостаточно прав")
        path = os.path.join(current_app.config["UPLOAD_FOLDER"], file.filename)
        if os.path.exists(path):
            os.remove(path)
        db.session.delete(file)
        db.session.commit()
        return {"message": "Файл удалён"}


# -------------------------------
# Маршрут проверки авторизации
# -------------------------------
@api_bp.route("/check_auth")
def check_auth():
    user = authenticate()
    if not user:
        abort(401, message="Требуется авторизация")
    return jsonify({"status": "ok", "user": user.username})


# -------------------------------
# Регистрация RESTful-ресурсов
# -------------------------------
api.add_resource(FileListAPI, "/files")
api.add_resource(FileUploadAPI, "/files/upload")
api.add_resource(FileDetailAPI, "/files/<int:file_id>")