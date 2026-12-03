import sqlite3

import pytest
from werkzeug.security import generate_password_hash

pytestmark = pytest.mark.historia('HU-01')


@pytest.mark.tipo('positivo')
def test_login_correcto(page):
    """Credenciales válidas permiten acceder al catálogo."""
    page.login()
    page.success('Sesión iniciada correctamente.')
    assert page.el('new-book').is_displayed()


@pytest.mark.tipo('negativo')
def test_login_clave_incorrecta(page):
    """Una contraseña incorrecta impide iniciar sesión."""
    page.login(clave='Incorrecta123!')
    page.error('Usuario o contraseña incorrectos.')
    page.open('/')
    assert '/login' in page.driver.current_url
    page.login(clave='Incorrecta123!')


@pytest.mark.tipo('limite')
@pytest.mark.parametrize('usuario,clave', [('abc', 'Clave123'), ('u' * 32, 'P' * 64)], ids=['minimos-3-8', 'maximos-32-64'])
def test_login_limites_validos(page, live_app, usuario, clave):
    """Usuarios preparados en los límites exactos pueden autenticarse."""
    with sqlite3.connect(live_app['database']) as conn:
        conn.execute('INSERT INTO usuarios VALUES (?,?)', (usuario, generate_password_hash(clave)))
    page.login(usuario, clave)
    page.success('Sesión iniciada correctamente.')


@pytest.mark.tipo('limite')
@pytest.mark.parametrize('usuario,clave', [('ab', 'Clave123'), ('u' * 33, 'Clave123'), ('abc', 'P' * 7), ('abc', 'P' * 65)],
                         ids=['usuario-2', 'usuario-33', 'clave-7', 'clave-65'])
def test_login_fuera_de_limites(page, usuario, clave):
    """Se rechazan longitudes inmediatamente fuera del rango permitido."""
    page.login(usuario, clave)
    page.error('El usuario debe tener de 3 a 32 caracteres')
    assert '/login' in page.driver.current_url


@pytest.mark.tipo('negativo')
def test_ruta_protegida_y_logout(page):
    """El CRUD exige sesión y cerrar sesión revoca el acceso."""
    page.open('/libros/nuevo')
    assert '/login' in page.driver.current_url
    page.login()
    page.click('logout')
    page.open('/libros/nuevo')
    assert page.el('login-submit').is_displayed()
