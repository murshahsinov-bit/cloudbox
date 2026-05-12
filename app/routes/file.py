from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app, send_from_directory, abort
from flask_login import login_required, current_user
from app import db
from app.models import File
from app.utils import allowed_file, generate_unique_filename
import os

file_bp = Blueprint('file_bp', __name__)

@file_bp.route('/upload', methods=['GET', 'POST'])
@login_required
def upload():
    if request.method == 'POST':
        if 'file' not in request.files:
            flash('Файл не выбран', 'danger')
            return redirect(request.url)
        f = request.files['file']
        if f.filename == '':
            flash('Нет выбранного файла', 'danger')
            return redirect(request.url)
        if f and allowed_file(f.filename):
            original_name = f.filename
            unique_name = generate_unique_filename(original_name)
            path = os.path.join(current_app.config['UPLOAD_FOLDER'], unique_name)
            f.save(path)
            size = os.path.getsize(path)
            file_record = File(filename=unique_name, original_name=original_name, size=size, user_id=current_user.id)
            db.session.add(file_record)
            db.session.commit()
            flash('Файл успешно загружен', 'success')
            return redirect(url_for('main.index'))
        else:
            flash('Недопустимый тип файла', 'danger')
    return render_template('upload.html')

@file_bp.route('/download/<int:file_id>')
@login_required
def download(file_id):
    file = File.query.get_or_404(file_id)
    if file.user_id != current_user.id and not file.is_public:
        abort(403)
    return send_from_directory(current_app.config['UPLOAD_FOLDER'], file.filename, as_attachment=True, download_name=file.original_name)

@file_bp.route('/delete/<int:file_id>', methods=['POST'])
@login_required
def delete(file_id):
    file = File.query.get_or_404(file_id)
    if file.user_id != current_user.id:
        abort(403)
    path = os.path.join(current_app.config['UPLOAD_FOLDER'], file.filename)
    if os.path.exists(path):
        os.remove(path)
    db.session.delete(file)
    db.session.commit()
    flash('Файл удалён', 'info')
    return redirect(url_for('main.index'))

@file_bp.route('/toggle_public/<int:file_id>', methods=['POST'])
@login_required
def toggle_public(file_id):
    file = File.query.get_or_404(file_id)
    if file.user_id != current_user.id:
        abort(403)
    file.is_public = not file.is_public
    db.session.commit()
    status = 'публичным' if file.is_public else 'приватным'
    flash(f'Файл стал {status}', 'info')
    return redirect(url_for('main.index'))