import pytest

pytestmark = pytest.mark.historia('HU-05')


@pytest.mark.tipo('positivo')
def test_eliminar_seleccionado(logged, seed):
    """Confirmar elimina sólo el libro elegido y conserva los demás."""
    book_id = seed()
    seed('El principito', 'Antoine')
    logged.open('/')
    logged.action(book_id, 'delete')
    assert logged.el('delete-title').text == 'La tregua'
    logged.click('confirm-delete')
    logged.success('Libro eliminado correctamente.')
    logged.driver.refresh()
    assert logged.titles() == ['El principito']


@pytest.mark.tipo('negativo')
def test_cancelar_eliminacion(logged, seed):
    """Cancelar la confirmación conserva el libro."""
    book_id = seed()
    logged.open('/')
    logged.action(book_id, 'delete')
    logged.click('cancel-delete')
    logged.driver.refresh()
    assert logged.titles() == ['La tregua']


@pytest.mark.tipo('limite')
def test_eliminar_ultimo_libro(logged, seed):
    """Eliminar el único registro deja el catálogo en cero."""
    book_id = seed()
    logged.open('/')
    logged.action(book_id, 'delete')
    logged.click('confirm-delete')
    logged.success('Libro eliminado correctamente.')
    assert logged.el('total').text == '0'
    assert logged.el('empty-state').is_displayed()


@pytest.mark.tipo('limite')
def test_eliminar_catalogo_vacio(logged):
    """En una colección vacía, eliminar un ID ausente no cambia datos."""
    logged.open('/libros/1/eliminar')
    logged.error('El libro no existe o ya fue eliminado.')
