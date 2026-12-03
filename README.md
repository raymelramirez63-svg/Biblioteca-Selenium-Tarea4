# Biblioteca Selenium — Tarea 4

Aplicación web individual de catálogo de libros con inicio de sesión, CRUD, búsqueda y pruebas de extremo a extremo escritas en Python con **Selenium WebDriver**, pytest y pytest-html. No utiliza Selenium IDE.

Este repositorio es independiente de [Biblioteca-p3](https://github.com/raymelramirez63-svg/Biblioteca-p3). Retoma su dominio y esquema SQLite de libros (id, título, autor); añade interfaz Flask, autenticación, validación, protección CSRF y automatización. No requiere descargar ni modificar el proyecto de la Tarea 3.

## Preparar y ejecutar

Requisitos: Python 3.12 o superior, Google Chrome y conexión a Internet para la instalación inicial y Selenium Manager.

```powershell
git clone https://github.com/raymelramirez63-svg/Biblioteca-Selenium-Tarea4.git
cd Biblioteca-Selenium-Tarea4
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Abrir http://127.0.0.1:5000. Cuenta local de demostración: **bibliotecario / Biblioteca2026!**. Son datos de prueba publicados intencionalmente. Las contraseñas se almacenan mediante hash. La aplicación se sirve sólo en localhost; esta cuenta no debe usarse en un despliegue público.

En Linux/macOS, usar `python3` y `.venv/bin/python` en lugar de las rutas de Windows.

## Ejecutar Selenium

No es necesario arrancar la aplicación antes: pytest crea y detiene su propio servidor, con un puerto libre y una base SQLite temporal por escenario.

```powershell
.\.venv\Scripts\python.exe -m pytest
```

Para grabar la ejecución con Chrome visible:

```powershell
.\.venv\Scripts\python.exe -m pytest --headed --demo-delay=1
```

Se generan `reports/latest/reporte.html` y una imagen PNG por caso en `reports/latest/capturas/`. El HTML incluye las imágenes en base64 y puede abrirse sin conexión. Cada prueba lleva historia, tipo y descripción. Los fallos también generan captura si el navegador llegó a iniciarse. Si falla la captura, el escenario no se da por aprobado.

## Cobertura

| Historia | Flujo | Casos |
|---|---|---:|
| HU-01 | Iniciar y cerrar sesión; proteger rutas | 9 |
| HU-02 | Registrar libros | 7 |
| HU-03 | Consultar y buscar | 5 |
| HU-04 | Editar libros | 7 |
| HU-05 | Eliminar con confirmación | 4 |
| **Total** | **Positivos, negativos y límites** | **32** |

Los datos iniciales se preparan directamente en SQLite para aislar las pruebas. Las acciones del flujo evaluado y sus comprobaciones se realizan mediante Selenium en Chrome. Se emplean Page Objects, localizadores estables y esperas explícitas. `--demo-delay` sólo facilita la grabación; no sustituye las esperas.

Reglas: usuario 3–32 caracteres; contraseña 8–64; título 1–120; autor 1–80; búsqueda 0–120. Se recortan espacios exteriores del usuario, título, autor y búsqueda. La contraseña se compara exactamente. La búsqueda es literal, parcial y no distingue mayúsculas. Eliminar exige una confirmación POST. El catálogo vacío es válido.

## Estructura

```text
app.py                 Aplicación, rutas, autenticación y persistencia
templates/             Pantallas web
static/style.css       Diseño adaptable
tests/pages.py         Page Object
tests/conftest.py      Servidor, navegador, aislamiento y evidencias
tests/test_*.py        32 escenarios trazables a HU-01 ... HU-05
docs/                  Material de preparación del tablero y del video
reports/entrega/       Evidencia de la ejecución verificada, ejecución verificada
```

## Documentación obligatoria y entrega

Las cinco historias están documentadas en [Jira: tablero KAN](https://raymelramirez63.atlassian.net/jira/software/projects/KAN/boards/1): [HU-01](https://raymelramirez63.atlassian.net/browse/KAN-4), [HU-02](https://raymelramirez63.atlassian.net/browse/KAN-5), [HU-03](https://raymelramirez63.atlassian.net/browse/KAN-6), [HU-04](https://raymelramirez63.atlassian.net/browse/KAN-7) y [HU-05](https://raymelramirez63.atlassian.net/browse/KAN-8). Cada una incluye aceptación, rechazo, escenarios y enlaces a las evidencias.

**Resultado verificado: 32 pruebas aprobadas, 0 fallidas, en 150,96 segundos.** Reporte autocontenido: [reports/entrega/reporte.html](reports/entrega/reporte.html), con 32 capturas incorporadas y [32 PNG independientes](reports/entrega/capturas/). Descargar el HTML y abrirlo en un navegador; la vista de código de GitHub no ejecuta el reporte.

Entorno: Windows, Python 3.12.14, Selenium 4.54.0, Chrome 158.0.8127.37. En el entorno aislado de Codex se usó `python -m pytest --restricted-env` para compatibilidad con el arranque de Chrome. Esta opción desactiva el sandbox sólo en el navegador temporal de pruebas locales; no se usa por defecto ni modifica Chrome personal. Fuera de ese entorno, usar el comando normal.

Ver `docs/ENTREGA.txt` para el estado de los enlaces y `docs/GUION_VIDEO.txt` para la grabación. El informe de esta entrega se conserva separado de las ejecuciones posteriores en `reports/latest`.

## Referencias técnicas

- [Selenium: primeros pasos](https://www.selenium.dev/documentation/webdriver/getting_started/)
- [pytest-html: informes y capturas](https://pytest-html.readthedocs.io/en/latest/user_guide.html)
- [Flask: guía oficial](https://flask.palletsprojects.com/en/stable/quickstart/)
