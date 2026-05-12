from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from flask_login import login_required, current_user
from app import db
from app.models import Note
from app.forms import NoteForm
from app.services.geocoder import get_coordinates
from app.services.static_maps import get_map_image_url

notes_bp = Blueprint('notes_bp', __name__)


@notes_bp.route('/')
@login_required
def list_notes():
    notes = Note.query.filter_by(user_id=current_user.id).order_by(Note.created_date.desc()).all()
    return render_template('notes_list.html', notes=notes)


@notes_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create_note():
    form = NoteForm()
    if form.validate_on_submit():
        city = form.city.data.strip()
        street = form.street.data.strip()
        full_address = f"Россия, {city}, {street}"

        coords = get_coordinates(full_address)
        if coords is None:
            flash('Не удалось определить координаты. Проверьте адрес.', 'danger')
            return render_template('note_create.html', form=form)

        lon, lat = coords
        map_url = get_map_image_url(lon, lat)

        note = Note(
            text=form.text.data,
            address=f"{city}, {street}",
            latitude=lat,
            longitude=lon,
            map_image_url=map_url,
            user_id=current_user.id
        )
        db.session.add(note)
        db.session.commit()
        flash('Заметка сохранена!', 'success')
        return redirect(url_for('notes_bp.list_notes'))
    return render_template('note_create.html', form=form)


@notes_bp.route('/<int:note_id>')
@login_required
def view_note(note_id):
    note = Note.query.get_or_404(note_id)
    if note.user_id != current_user.id:
        abort(403)
    return render_template('note_detail.html', note=note)


@notes_bp.route('/delete/<int:note_id>', methods=['POST'])
@login_required
def delete_note(note_id):
    note = Note.query.get_or_404(note_id)
    if note.user_id != current_user.id:
        abort(403)
    db.session.delete(note)
    db.session.commit()
    flash('Заметка удалена', 'info')
    return redirect(url_for('notes_bp.list_notes'))