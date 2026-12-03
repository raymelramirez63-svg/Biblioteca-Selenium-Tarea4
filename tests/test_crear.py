import pytest

pytestmark = pytest.mark.historia('HU-02')


@pytest.mark.tipo('positivo')
def test_crear_libro(logged):
    """Registrar un libro lo guarda y lo mantiene tras recargar."""
    logged.create('La tregua', 'Mario Benedetti')
    logged.success('Libro registrado correctamente.')
    logged.driver.refresh()
    assert logged.titles() == ['La tregua']
    assert 'Mario Benedetti' in logged.rows()[0].text


@pytest.mark.tipo('negativo')
@pytest.mark.parametrize('titulo,autor', [('   ', 'Autor'), ('Libro', '   ')], ids=['titulo-vacio', 'autor-vacio'])
def test_crear_campos_vacios(logged, titulo, autor):
    """Un campo compuesto sólo por espacios no crea registros."""
    logged.create(titulo, autor)
    logged.error('debe tener entre 1 y')
    # Otra pestaña comprueba que el catálogo sigue vacío y conserva la evidencia del error.
    current = logged.driver.current_window_handle
    logged.driver.switch_to.new_window('tab')
    logged.open('/')
    assert logged.el('total').text == '0'
    logged.driver.close()
    logged.driver.switch_to.window(current)


@pytest.mark.tipo('limite')
@pytest.mark.parametrize('titulo,autor', [('L', 'A'), ('T' * 120, 'A' * 80)], ids=['minimos-1-1', 'maximos-120-80'])
def test_crear_limites_validos(logged, titulo, autor):
    """Se aceptan los límites exactos de título y autor."""
    logged.create(titulo, autor)
    logged.success('Libro registrado correctamente.')
    assert logged.titles() == [titulo]
    assert autor in logged.rows()[0].text


@pytest.mark.tipo('limite')
@pytest.mark.parametrize('titulo,autor', [('T' * 121, 'Autor'), ('Libro', 'A' * 81)], ids=['titulo-121', 'autor-81'])
def test_crear_excede_limite(logged, titulo, autor):
    """Un carácter adicional al máximo se rechaza en el servidor."""
    logged.create(titulo, autor)
    logged.error('debe tener entre 1 y')
