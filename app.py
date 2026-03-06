from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from models import db, User
from werkzeug.security import generate_password_hash

app = Flask(__name__)
app.config['SECRET_KEY'] = 'supersecretkey'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

with app.app_context():
    db.create_all()
    # Создаем первого админа, если нет ни одного пользователя
    if User.query.count() == 0:
        admin = User(
            username='admin',
            email='admin@example.com',
            password_hash=generate_password_hash('admin123'),  # Исправлено
            is_admin=True
        )
        db.session.add(admin)
        db.session.commit()
        print("Создан администратор: admin@example.com / admin123")

login_manager = LoginManager(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Импортируем routes после инициализации app
from routes import *

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5004, debug=True)



# URL	Методы	Описание	Доступ
# /register	GET, POST	Регистрация	Все
# /login	GET, POST	Вход	Все
# /profile	GET, POST	Личный кабинет	Авторизованные
# /logout	GET	Выход	Авторизованные
# /admin	GET	Админ-панель	Администраторы
# /admin/delete_user/<id>	GET	Удалить пользователя	Администраторы
# /admin/make_admin/<id>	GET	Назначить администратора	Администраторы

# При первом запуске создастся администратор:
#
# username admin
#
# Email: admin@example.com
#
# Пароль: admin123