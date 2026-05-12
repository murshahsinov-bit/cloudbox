from flask import Blueprint, render_template, redirect, url_for, flash, request, session
from flask_login import login_user, logout_user, current_user, login_required
from app import db
from app.models import User
from app.forms import RegistrationForm, LoginForm
import random

auth = Blueprint('auth', __name__)

@auth.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))

    form = RegistrationForm()

    if request.method == 'GET':
        a = random.randint(2, 15)
        b = random.randint(1, 10)
        session['captcha_sum'] = a + b
        return render_template('register.html', form=form, captcha_a=a, captcha_b=b)

    if form.validate_on_submit():
        real_sum = session.get('captcha_sum')
        if real_sum is None or form.captcha_answer.data != real_sum:
            flash('Неправильный ответ на капчу. Попробуйте ещё раз.', 'danger')
            a = random.randint(2, 15)
            b = random.randint(1, 10)
            session['captcha_sum'] = a + b
            return render_template('register.html', form=form, captcha_a=a, captcha_b=b)

        session.pop('captcha_sum', None)

        if form.password.data != form.confirm_password.data:
            flash('Пароли не совпадают', 'danger')
            return render_template('register.html', form=form)

        if User.query.filter_by(email=form.email.data).first():
            flash('Пользователь с таким email уже существует', 'danger')
            return render_template('register.html', form=form)

        user = User(username=form.username.data, email=form.email.data)
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash('Аккаунт создан! Теперь можно войти.', 'success')
        return redirect(url_for('auth.login'))

    a = random.randint(2, 15)
    b = random.randint(1, 10)
    session['captcha_sum'] = a + b
    return render_template('register.html', form=form, captcha_a=a, captcha_b=b)

@auth.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))

    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and user.check_password(form.password.data):
            login_user(user, remember=form.remember.data)
            flash(f'Добро пожаловать, {user.username}!', 'success')
            next_page = request.args.get('next')
            return redirect(next_page or url_for('main.index'))
        else:
            flash('Неверный email или пароль', 'danger')
    return render_template('login.html', form=form)

@auth.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Вы вышли из системы.', 'info')
    return redirect(url_for('main.index'))