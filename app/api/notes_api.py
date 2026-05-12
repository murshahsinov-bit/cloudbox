from flask import Blueprint, request
from flask_restful import Api, Resource, abort
from app import db
from app.models import Note
from app.services.geocoder import get_coordinates
from app.services.static_maps import get_map_image_url
from .file_api import login_required_api

notes_api_bp = Blueprint('notes_api_bp', __name__)
api = Api(notes_api_bp)


class NotesListAPI(Resource):
    @login_required_api
    def get(self, user):
        notes = Note.query.filter_by(user_id=user.id).order_by(Note.created_date.desc()).all()
        result = [{
            'id': n.id,
            'text': n.text,
            'address': n.address,
            'latitude': n.latitude,
            'longitude': n.longitude,
            'map_image_url': n.map_image_url,
            'created_date': n.created_date.isoformat()
        } for n in notes]
        return {'notes': result}

    @login_required_api
    def post(self, user):
        data = request.get_json(silent=True) or {}
        text = data.get('text', '').strip()
        address = data.get('address', '').strip()
        if not text or not address:
            abort(400, message="Поля text и address обязательны")
        coords = get_coordinates(address)
        if coords is None:
            abort(400, message="Не удалось определить координаты по адресу")
        lon, lat = coords
        map_url = get_map_image_url(lon, lat)
        note = Note(
            text=text,
            address=address,
            latitude=lat,
            longitude=lon,
            map_image_url=map_url,
            user_id=user.id
        )
        db.session.add(note)
        db.session.commit()
        return {'message': 'Заметка создана', 'note_id': note.id}, 201


class NoteDetailAPI(Resource):
    @login_required_api
    def get(self, user, note_id):
        note = Note.query.get_or_404(note_id)
        if note.user_id != user.id:
            abort(403, message="Недостаточно прав")
        return {
            'id': note.id,
            'text': note.text,
            'address': note.address,
            'latitude': note.latitude,
            'longitude': note.longitude,
            'map_image_url': note.map_image_url,
            'created_date': note.created_date.isoformat()
        }

    @login_required_api
    def delete(self, user, note_id):
        note = Note.query.get_or_404(note_id)
        if note.user_id != user.id:
            abort(403, message="Недостаточно прав")
        db.session.delete(note)
        db.session.commit()
        return {'message': 'Заметка удалена'}


api.add_resource(NotesListAPI, '/notes')
api.add_resource(NoteDetailAPI, '/notes/<int:note_id>')