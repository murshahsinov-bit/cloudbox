from flask import Blueprint, render_template
from flask_login import login_required, current_user
from app import db
from app.models import File, Note

main = Blueprint('main', __name__)

@main.route('/')
@main.route('/index')
@login_required
def index():
    # Мои файлы
    my_files = File.query.filter_by(user_id=current_user.id).order_by(File.upload_date.desc()).all()
    # Публичные файлы других пользователей
    public_files = File.query.filter(
        File.user_id != current_user.id,
        File.is_public == True
    ).order_by(File.upload_date.desc()).all()
    # Все заметки пользователя
    notes = Note.query.filter_by(user_id=current_user.id).order_by(Note.created_date.desc()).all()

    return render_template('index.html', my_files=my_files, public_files=public_files, notes=notes)