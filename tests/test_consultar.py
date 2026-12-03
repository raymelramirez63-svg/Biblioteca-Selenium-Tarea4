import pytest

pytestmark = pytest.mark.historia('HU-03')


@pytest.mark.tipo('positivo')
def test_buscar_titulo_y_autor(logged, seed):
    """La búsqueda encuentra título y autor sin distinguir mayúsculas."""
    seed()
    seed('El principito', 'Antoine de Saint-Exupéry')
    logged.open('/')
    logged.search('BENEDETTI')
    assert logged.titles() == ['La tregua']
    logged.search('PRINCIPITO')
    assert logged.titles() == ['El principito']


@pytest.mark.tipo('negativo')
def test_busqueda_sin_resultados(logged, seed):
    """Una búsqueda inexistente muestra cero resultados sin borrar libros."""
    seed()
    logged.open('/')
    logged.search('No existe este título')
    assert logged.el('results-count').text == '0'
    assert logged.el('total').text == '1'
    assert 'No se encontraron libros.' in logged.el('empty-state').text


@pytest.mark.tipo('limite')
def test_busqueda_vacia(logged, seed):
    """Una consulta de cero caracteres lista todo el catálogo."""
    seed()
    seed('El principito', 'Antoine')
    logged.open('/')
    logged.search('')
    assert len(logged.rows()) == 2


@pytest.mark.tipo('limite')
def test_busqueda_120_caracteres(logged, seed):
    """Se permite buscar el título de longitud máxima."""
    seed('T' * 120)
    logged.open('/')
    logged.search('T' * 120)
    assert logged.titles() == ['T' * 120]


@pytest.mark.tipo('limite')
def test_busqueda_121_caracteres(logged):
    """La consulta de 121 caracteres se rechaza con mensaje explícito."""
    logged.search('T' * 121)
    logged.error('La búsqueda admite hasta 120 caracteres.')
