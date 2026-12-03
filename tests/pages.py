"""Page Object: localizadores estables y esperas explícitas."""
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


class BibliotecaPage:
    def __init__(self, driver, base_url):
        self.driver = driver
        self.base_url = base_url
        self.wait = WebDriverWait(driver, 10)

    def open(self, path='/'):
        self.driver.get(self.base_url + path)
        return self

    def el(self, element_id):
        return self.wait.until(EC.visibility_of_element_located((By.ID, element_id)))

    def fill(self, element_id, text):
        field = self.el(element_id)
        field.clear()
        field.send_keys(text)

    def click(self, element_id):
        old_page = self.driver.find_element(By.TAG_NAME, 'html')
        self.wait.until(EC.element_to_be_clickable((By.ID, element_id))).click()
        self.wait.until(lambda d: d.find_element(By.TAG_NAME, 'html').id != old_page.id)
        self.wait.until(EC.presence_of_element_located((By.TAG_NAME, 'main')))

    def login(self, usuario='bibliotecario', clave='Biblioteca2026!'):
        self.open('/login')
        self.fill('usuario', usuario)
        self.fill('clave', clave)
        self.click('login-submit')
        return self

    def save(self, titulo, autor):
        self.fill('titulo', titulo)
        self.fill('autor', autor)
        self.click('save-book')

    def create(self, titulo, autor):
        self.open('/libros/nuevo')
        self.save(titulo, autor)

    def search(self, query):
        self.fill('q', query)
        self.click('search-submit')

    def rows(self):
        return self.driver.find_elements(By.CSS_SELECTOR, 'tbody tr')

    def action(self, book_id, action):
        old_page = self.driver.find_element(By.TAG_NAME, 'html')
        self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR,
            f'tr[data-book-id="{book_id}"] a[data-action="{action}"]'))).click()
        self.wait.until(lambda d: d.find_element(By.TAG_NAME, 'html').id != old_page.id)
        self.wait.until(EC.presence_of_element_located((By.TAG_NAME, 'main')))

    def titles(self):
        return [e.text for e in self.driver.find_elements(By.CSS_SELECTOR, '.book-title')]

    def error(self, message):
        assert message in self.el('error').text

    def success(self, message):
        assert message in self.el('message').text
