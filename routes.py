from flask import render_template, redirect, url_for, flash, request
from flask_login import login_user, login_required, current_user, logout_user
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User
from forms import RegistrationForm, LoginForm
from app import app


@app.route('/register', methods=['GET', 'POST'])
def register():
    form = RegistrationForm()
    if form.validate_on_submit():
        # Проверяем, существует ли пользователь с таким email
        existing_user = User.query.filter_by(email=form.email.data).first()
        if existing_user:
            flash('Пользователь с таким email уже существует', 'danger')
            return render_template('register.html', form=form)

        # Проверяем, существует ли пользователь с таким именем
        existing_username = User.query.filter_by(username=form.username.data).first()
        if existing_username:
            flash('Пользователь с таким именем уже существует', 'danger')
            return render_template('register.html', form=form)

        hashed_password = generate_password_hash(form.password.data)
        user = User(
            username=form.username.data,
            email=form.email.data,
            password_hash=hashed_password,
            is_admin=False
        )
        db.session.add(user)
        db.session.commit()
        flash('Регистрация успешна! Теперь войдите в систему.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html', form=form)


@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and user.check_password(form.password.data):
            login_user(user, remember=form.remember.data)
            flash('Вы вошли в систему!', 'success')
            return redirect(url_for('profile'))
        else:
            flash('Неправильный email или пароль', 'danger')
    return render_template('login.html', form=form)


@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    if request.method == 'POST':
        # Проверяем уникальность нового email
        new_email = request.form.get('email')
        if new_email != current_user.email:
            existing_user = User.query.filter_by(email=new_email).first()
            if existing_user:
                flash('Этот email уже используется другим пользователем', 'danger')
                return render_template('profile.html', user=current_user)

        # Проверяем уникальность нового имени
        new_username = request.form.get('username')
        if new_username != current_user.username:
            existing_user = User.query.filter_by(username=new_username).first()
            if existing_user:
                flash('Это имя уже используется другим пользователем', 'danger')
                return render_template('profile.html', user=current_user)

        current_user.username = new_username
        current_user.email = new_email
        db.session.commit()
        flash('Профиль обновлён!', 'success')
    return render_template('profile.html', user=current_user)


@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Вы вышли из системы.', 'info')
    return redirect(url_for('login'))


@app.route('/admin')
@login_required
def admin_panel():
    if not current_user.is_admin:
        return "Доступ запрещен (403)", 403

    users = User.query.all()
    return render_template('admin.html', users=users)


@app.route('/admin/delete_user/<int:user_id>')
@login_required
def delete_user(user_id):
    if not current_user.is_admin:
        return "Доступ запрещен (403)", 403

    user = User.query.get_or_404(user_id)
    if user.id == current_user.id:
        flash('Нельзя удалить самого себя!', 'danger')
        return redirect(url_for('admin_panel'))

    db.session.delete(user)
    db.session.commit()
    flash(f'Пользователь {user.username} удален', 'success')
    return redirect(url_for('admin_panel'))


@app.route('/admin/make_admin/<int:user_id>')
@login_required
def make_admin(user_id):
    if not current_user.is_admin:
        return "Доступ запрещен (403)", 403

    user = User.query.get_or_404(user_id)
    user.is_admin = True
    db.session.commit()
    flash(f'Пользователь {user.username} теперь администратор', 'success')
    return redirect(url_for('admin_panel'))


# Добавим главную страницу
@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('profile'))
    return redirect(url_for('login'))

# URL	Методы	Описание	Доступ
# /register	GET, POST	Регистрация	Все
# /login	GET, POST	Вход	Все
# /profile	GET, POST	Личный кабинет	Авторизованные
# /logout	GET	Выход	Авторизованные
# /admin	GET	Админ-панель	Администраторы
# /admin/delete_user/<id>	GET	Удалить пользователя	Администраторы
# /admin/make_admin/<id>	GET	Назначить администратора	Администраторы
