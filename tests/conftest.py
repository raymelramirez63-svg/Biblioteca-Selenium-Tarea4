"""Servidor y SQLite aislados por prueba; evidencia para TODOS los escenarios."""
import base64
import html
import os
import re
import sqlite3
import threading
import time
from pathlib import Path

import pytest
import pytest_html
from pytest_metadata.plugin import metadata_key
from selenium import webdriver
from werkzeug.serving import make_server

from app import create_app

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('SE_CACHE_PATH', str(ROOT / '.selenium-cache'))


def pytest_addoption(parser):
    parser.addoption('--headed', action='store_true', help='Mostrar Chrome para grabar el video')
    parser.addoption('--demo-delay', type=float, default=0, help='Pausa visual al capturar cada caso')
    parser.addoption('--restricted-env', action='store_true', help='Compatibilidad de Chrome con el entorno aislado de Codex; sólo pruebas locales')


def pytest_configure(config):
    # Evitar publicar rutas de usuario, nombres de equipo o variables del entorno.
    config.stash[metadata_key] = {'Proyecto': 'Biblioteca Selenium', 'Automatización': 'Selenium WebDriver + Chrome'}


@pytest.fixture
def live_app(tmp_path):
    database = tmp_path / 'prueba.sqlite3'
    app = create_app({'TESTING': True, 'DATABASE': str(database), 'SECRET_KEY': 'clave-solo-para-pruebas'})
    server = make_server('127.0.0.1', 0, app, threaded=True)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield {'url': f'http://127.0.0.1:{server.server_port}', 'database': database}
    server.shutdown()
    server.server_close()
    thread.join(timeout=5)


@pytest.fixture
def seed(live_app):
    def insert(titulo='La tregua', autor='Mario Benedetti'):
        with sqlite3.connect(live_app['database']) as conn:
            return conn.execute('INSERT INTO libros(titulo,autor) VALUES (?,?)', (titulo, autor)).lastrowid
    return insert


@pytest.fixture
def driver(request, tmp_path):
    options = webdriver.ChromeOptions()
    if not request.config.getoption('--headed'):
        options.add_argument('--headless=new')
    if request.config.getoption('--restricted-env'):
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-gpu')
    options.add_argument('--window-size=1440,1000')
    options.add_argument(f'--user-data-dir={tmp_path / "chrome-profile"}')
    options.add_argument('--disable-search-engine-choice-screen')
    options.add_experimental_option('prefs', {'credentials_enable_service': False,
                                             'profile.password_manager_enabled': False})
    browser = webdriver.Chrome(options=options)
    browser.set_page_load_timeout(20)
    yield browser
    browser.quit()


@pytest.fixture
def page(driver, live_app):
    from tests.pages import BibliotecaPage
    return BibliotecaPage(driver, live_app['url'])


@pytest.fixture
def logged(page):
    page.login()
    return page


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    story = item.get_closest_marker('historia')
    kind = item.get_closest_marker('tipo')
    report.description = f"{story.args[0] if story else ''} · {kind.args[0] if kind else ''} · {item.function.__doc__ or ''}"
    if report.when == 'call' or (report.when == 'setup' and report.failed):
        browser = item.funcargs.get('driver')
        extras = getattr(report, 'extras', [])
        if browser is not None:
            delay = item.config.getoption('--demo-delay')
            if delay > 0:
                time.sleep(delay)  # Sólo presentación del video; no sincroniza las pruebas.
            try:
                png = browser.get_screenshot_as_png()
                folder = Path(item.config.option.htmlpath).resolve().parent / 'capturas'
                folder.mkdir(parents=True, exist_ok=True)
                name = re.sub(r'[^A-Za-z0-9_-]', '_', item.name) + '.png'
                (folder / name).write_bytes(png)
                extras.append(pytest_html.extras.png(base64.b64encode(png).decode('ascii'), name='Captura del escenario'))
            except Exception as error:
                if report.passed:
                    report.outcome = 'failed'
                    report.longrepr = f'No se pudo capturar la evidencia: {error}'
        report.extras = extras


def pytest_html_report_title(report):
    report.title = 'Biblioteca Selenium — Resultados y evidencias'


def pytest_html_results_table_header(cells):
    cells.insert(2, '<th>Historia · Tipo · Escenario</th>')


def pytest_html_results_table_row(report, cells):
    cells.insert(2, f'<td>{html.escape(getattr(report, "description", ""))}</td>')
