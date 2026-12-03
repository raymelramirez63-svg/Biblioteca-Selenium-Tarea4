"""Biblioteca Selenium: interfaz web independiente de Biblioteca-p3."""
import os
import secrets
import sqlite3
from functools import wraps
from pathlib import Path

from flask import Flask, abort, flash, g, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash


def create_app(config=None):
    app = Flask(__name__)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get('BIBLIOTECA_SECRET') or secrets.token_hex(32),
        DATABASE=str(Path(app.instance_path) / 'biblioteca.sqlite3'),
        SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE='Lax',
        MAX_CONTENT_LENGTH=16384,
    )
    if config:
        app.config.update(config)
    Path(app.config['DATABASE']).parent.mkdir(parents=True, exist_ok=True)

    def db():
        if 'db' not in g:
            g.db = sqlite3.connect(app.config['DATABASE'])
            g.db.row_factory = sqlite3.Row
        return g.db

    @app.teardown_appcontext
    def close_db(error=None):
        conn = g.pop('db', None)
        if conn is not None:
            conn.close()

    with app.app_context():
        db().executescript('''
            CREATE TABLE IF NOT EXISTS usuarios (
                usuario TEXT PRIMARY KEY, clave_hash TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS libros (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titulo TEXT NOT NULL CHECK(length(titulo) BETWEEN 1 AND 120),
                autor TEXT NOT NULL CHECK(length(autor) BETWEEN 1 AND 80));
        ''')
        db().execute('INSERT OR IGNORE INTO usuarios VALUES (?, ?)',
                     ('bibliotecario', generate_password_hash('Biblioteca2026!')))
        db().commit()

    @app.context_processor
    def csrf_context():
        if 'csrf' not in session:
            session['csrf'] = secrets.token_hex(32)
        return {'csrf_token': session['csrf']}

    @app.before_request
    def verify_csrf():
        if request.method == 'POST':
            token = request.form.get('csrf_token', '')
            if not token or not secrets.compare_digest(token, session.get('csrf', '')):
                abort(400, description='La sesión del formulario caducó. Recarga la página.')

    def login_required(fn):
        @wraps(fn)
        def wrapped(*args, **kwargs):
            if not session.get('usuario'):
                return redirect(url_for('login'))
            return fn(*args, **kwargs)
        return wrapped

    @app.route('/login', methods=['GET', 'POST'])
    def login():
        error = None
        if request.method == 'POST':
            usuario = request.form.get('usuario', '').strip()
            clave = request.form.get('clave', '')
            if not (3 <= len(usuario) <= 32 and 8 <= len(clave) <= 64):
                error = 'El usuario debe tener de 3 a 32 caracteres y la contraseña de 8 a 64.'
            else:
                row = db().execute('SELECT * FROM usuarios WHERE usuario=?', (usuario,)).fetchone()
                if row and check_password_hash(row['clave_hash'], clave):
                    session.clear()
                    session['usuario'] = usuario
                    flash('Sesión iniciada correctamente.', 'success')
                    return redirect(url_for('catalogo'))
                error = 'Usuario o contraseña incorrectos.'
        return render_template('login.html', error=error)

    @app.post('/logout')
    def logout():
        session.clear()
        return redirect(url_for('login'))

    @app.get('/')
    @login_required
    def catalogo():
        q = request.args.get('q', '').strip()
        error = None
        rows = db().execute('SELECT * FROM libros ORDER BY id DESC').fetchall()
        total = len(rows)
        if len(q) > 120:
            rows = []
            error = 'La búsqueda admite hasta 120 caracteres.'
        elif q:
            rows = [r for r in rows if q.casefold() in r['titulo'].casefold()
                    or q.casefold() in r['autor'].casefold()]
        return render_template('catalogo.html', libros=rows, q=q, total=total, error=error)

    def find_book(book_id):
        book = db().execute('SELECT * FROM libros WHERE id=?', (book_id,)).fetchone()
        if book is None:
            abort(404, description='El libro no existe o ya fue eliminado.')
        return book

    def book_form(book=None):
        data = dict(book) if book is not None else {'titulo': '', 'autor': ''}
        error = None
        if request.method == 'POST':
            data = {key: request.form.get(key, '').strip() for key in ('titulo', 'autor')}
            if not 1 <= len(data['titulo']) <= 120:
                error = 'El título debe tener entre 1 y 120 caracteres.'
            elif not 1 <= len(data['autor']) <= 80:
                error = 'El autor debe tener entre 1 y 80 caracteres.'
            else:
                if book is None:
                    db().execute('INSERT INTO libros(titulo,autor) VALUES (?,?)',
                                 (data['titulo'], data['autor']))
                    message = 'Libro registrado correctamente.'
                else:
                    db().execute('UPDATE libros SET titulo=?,autor=? WHERE id=?',
                                 (data['titulo'], data['autor'], book['id']))
                    message = 'Libro actualizado correctamente.'
                db().commit()
                flash(message, 'success')
                return redirect(url_for('catalogo'))
        return render_template('form.html', data=data, editing=book is not None, error=error)

    @app.route('/libros/nuevo', methods=['GET', 'POST'])
    @login_required
    def crear():
        return book_form()

    @app.route('/libros/<int:book_id>/editar', methods=['GET', 'POST'])
    @login_required
    def editar(book_id):
        return book_form(find_book(book_id))

    @app.route('/libros/<int:book_id>/eliminar', methods=['GET', 'POST'])
    @login_required
    def eliminar(book_id):
        book = find_book(book_id)
        if request.method == 'POST':
            db().execute('DELETE FROM libros WHERE id=?', (book_id,))
            db().commit()
            flash('Libro eliminado correctamente.', 'success')
            return redirect(url_for('catalogo'))
        return render_template('eliminar.html', libro=book)

    @app.errorhandler(404)
    @app.errorhandler(400)
    def error_page(error):
        return render_template('error.html', error=error), error.code

    return app


if __name__ == '__main__':
    create_app().run(host='127.0.0.1', port=5000, debug=False)
