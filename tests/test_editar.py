import pytest

pytestmark = pytest.mark.historia('HU-04')


@pytest.mark.tipo('positivo')
def test_editar_libro(logged, seed):
    """Editar título y autor persiste ambos cambios con el mismo ID."""
    book_id = seed()
    logged.open('/')
    logged.action(book_id, 'edit')
    logged.save('Inventario', 'Mario Benedetti (edición revisada)')
    logged.success('Libro actualizado correctamente.')
    logged.driver.refresh()
    assert logged.titles() == ['Inventario']
    assert 'Mario Benedetti (edición revisada)' in logged.rows()[0].text
    assert logged.rows()[0].get_attribute('data-book-id') == str(book_id)


@pytest.mark.tipo('negativo')
def test_editar_titulo_vacio(logged, seed):
    """Un cambio inválido conserva el registro original."""
    book_id = seed()
    logged.open(f'/libros/{book_id}/editar')
    logged.save(' ', 'Autor cambiado')
    logged.error('El título debe tener entre 1 y 120 caracteres.')
    current = logged.driver.current_window_handle
    logged.driver.switch_to.new_window('tab')
    logged.open('/')
    assert logged.titles() == ['La tregua']
    assert 'Mario Benedetti' in logged.rows()[0].text
    logged.driver.close()
    logged.driver.switch_to.window(current)


@pytest.mark.tipo('limite')
@pytest.mark.parametrize('titulo,autor', [('L', 'A'), ('T' * 120, 'A' * 80)], ids=['minimos-1-1', 'maximos-120-80'])
def test_editar_limites_validos(logged, seed, titulo, autor):
    """Los valores mínimo y máximo se aceptan al actualizar."""
    book_id = seed()
    logged.open(f'/libros/{book_id}/editar')
    logged.save(titulo, autor)
    logged.success('Libro actualizado correctamente.')
    assert logged.titles() == [titulo]
    assert autor in logged.rows()[0].text


@pytest.mark.tipo('limite')
@pytest.mark.parametrize('titulo,autor', [('T' * 121, 'Autor'), ('Libro', 'A' * 81)], ids=['titulo-121', 'autor-81'])
def test_editar_excede_limite(logged, seed, titulo, autor):
    """No se permite superar el máximo al editar."""
    book_id = seed()
    logged.open(f'/libros/{book_id}/editar')
    logged.save(titulo, autor)
    logged.error('debe tener entre 1 y')


@pytest.mark.tipo('negativo')
def test_editar_id_inexistente(logged):
    """Un ID inexistente no abre un formulario de edición."""
    logged.open('/libros/999/editar')
    logged.error('El libro no existe o ya fue eliminado.')
