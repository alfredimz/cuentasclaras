# CuentasClaras

Aplicación web para dividir gastos entre roomies (personas que comparten departamento). Registra quién pagó cada gasto y entre quiénes se reparte, calcula cuánto debe cada roomie o cuánto le deben, propone los pagos que saldan las cuentas y registra los pagos entre roomies.

Se ejecuta en local, en un solo equipo y para un solo hogar, sin cuentas de usuario ni contraseñas. La moneda es el peso mexicano.

El contrato del desarrollo es [docs/PRD_REQUISITOS.md](docs/PRD_REQUISITOS.md) y la historia del proyecto, paso a paso, está en [docs/BITACORA.md](docs/BITACORA.md).

## Requisitos previos

- **Python 3.11 o superior.** Compruébalo con `python --version` (en macOS y Linux, `python3 --version`).
- **Conexión a internet en el primer arranque**, para descargar las dependencias. Después la aplicación funciona sin conexión, salvo la página `/docs`.
- **Un navegador actual**: Chromium (Chrome, Edge) o Firefox.
- En Debian y Ubuntu, el paquete `python3-venv`, que Python necesita para crear entornos virtuales.

No hace falta instalar nada más: ni base de datos, ni Node, ni git.

## Instalación

No hay un paso de instalación aparte. El comando de arranque prepara todo dentro de la carpeta del proyecto la primera vez:

1. Comprueba la versión de Python.
2. Crea el entorno virtual `.venv` (y lo recrea si está dañado).
3. Instala en él las 15 dependencias de `requirements.txt`, con versión fija.
4. Crea la base de datos `data/cuentasclaras.db`, vacía, si no existe.

En los arranques siguientes no reinstala nada, salvo que cambie `requirements.txt`. Nada se instala fuera de la carpeta del proyecto.

## Ejecución

Desde la carpeta del proyecto, un solo comando:

| Sistema | Comando |
| --- | --- |
| Windows (PowerShell o Símbolo del sistema) | `python run.py` |
| macOS y Linux | `python3 run.py` |

La consola muestra cada paso, la ruta de la base de datos en uso (línea «Base de datos:») y la dirección de la aplicación, y abre el navegador en ella:

- Interfaz: <http://127.0.0.1:8000/>
- Documentación de la API: <http://127.0.0.1:8000/docs>

Para detener el servidor, pulsa Ctrl+C en esa consola. Los datos se conservan entre un arranque y el siguiente.

Para probar la aplicación con datos de ejemplo desde el primer momento:

| Sistema | Comando |
| --- | --- |
| Windows | `python run.py --demo` |
| macOS y Linux | `python3 run.py --demo` |

## Opciones de `run.py`

| Opción | Qué hace |
| --- | --- |
| *(sin opciones)* | Prepara el entorno, arranca el servidor y abre el navegador en la interfaz. |
| `--demo` | Antes de arrancar, carga los datos de demostración si la base de datos está vacía. Si ya contiene datos, avisa y no modifica nada. |
| `--check` | Arranca el servidor, consulta el endpoint de salud, informa del resultado y se detiene, sin abrir el navegador. Si todo va bien, la última línea es «Comprobación superada» y el código de salida es 0; si algo falla, la última línea dice qué falló y el código es 1. |
| `--no-browser` | Arranca el servidor sin abrir el navegador. |
| `-h`, `--help` | Muestra la ayuda y termina. |

Las opciones se pueden combinar; por ejemplo, `python run.py --demo --check` carga los datos de demostración, comprueba que la aplicación responde y termina.

Una versión de Python insuficiente, un puerto ocupado o una configuración inválida detienen el arranque con un mensaje en español y código de salida 1.

### Configuración

La aplicación arranca sin configurar nada. Para cambiar un valor, define la variable de entorno o copia `.env.example` con el nombre `.env` y edítalo. La variable de entorno tiene prioridad sobre `.env`, y este sobre el valor por defecto.

| Variable | Valor por defecto | Significado |
| --- | --- | --- |
| `CUENTASCLARAS_HOST` | `127.0.0.1` | Dirección en la que escucha el servidor. Con el valor por defecto solo es accesible desde el propio equipo. |
| `CUENTASCLARAS_PORT` | `8000` | Puerto, de 1 a 65535. |
| `CUENTASCLARAS_DATABASE_PATH` | `data/cuentasclaras.db` | Archivo de la base de datos SQLite. Una ruta relativa se interpreta desde la carpeta del proyecto. |

## Datos de demostración

`python run.py --demo` carga tres roomies, seis gastos (al menos uno de cada categoría) y un pago. Las fechas se calculan hacia atrás desde el día de la carga, así que nunca son futuras.

Roomies: Ana, Luis y Sofía.

| Concepto | Monto | Categoría | Fecha | Pagó | Se reparte entre |
| --- | --- | --- | --- | --- | --- |
| Renta del mes | $12,000.00 | renta | hace 20 días | Ana | Ana, Luis y Sofía |
| Recibo de luz | $850.00 | servicios | hace 12 días | Luis | Ana, Luis y Sofía |
| Internet | $599.00 | servicios | hace 10 días | Sofía | Ana, Luis y Sofía |
| Súper de la semana | $1,234.50 | despensa | hace 6 días | Luis | Ana, Luis y Sofía |
| Artículos de limpieza | $310.00 | limpieza | hace 4 días | Sofía | Ana y Sofía |
| Pizza del viernes | $450.00 | otros | ayer | Ana | Ana y Luis |

Pago: Luis le pagó $2,000.00 a Ana hace 3 días.

Con esos datos, la aplicación debe mostrar:

- **Saldos:** a Ana le deben $5,175.49, Luis debe $1,035.00 y Sofía debe $4,140.49.
- **Pagos sugeridos:** Sofía le paga a Ana $4,140.49 y Luis le paga a Ana $1,035.00.
- **Resumen:** total $15,443.50; renta $12,000.00, servicios $1,449.00, despensa $1,234.50, limpieza $310.00 y otros $450.00.

Cómo se comporta la carga:

- **Solo sobre una base vacía**, es decir, sin ningún roomie, ningún gasto y ningún pago. En el primer arranque la base se crea vacía y `--demo` la llena.
- **Si la base ya contiene datos**, la consola lo avisa y no se modifica nada. Por eso ejecutar `--demo` dos veces no duplica los datos.
- Los datos pasan por las mismas validaciones y los mismos servicios que las peticiones de la API; no se escriben directamente en la base. Todos se validan antes de guardar el primero.
- Son datos normales: se pueden editar y eliminar desde la interfaz.

### Empezar de cero

Para volver a una base vacía hay dos formas, las dos con la aplicación detenida:

1. **Borrar el archivo `data/cuentasclaras.db`.** Se crea de nuevo, vacío, en el siguiente arranque. **Borrarlo no se puede deshacer:** se pierden todos los datos registrados.
2. **Usar otro archivo**, sin tocar el anterior, con la variable `CUENTASCLARAS_DATABASE_PATH`:

   ```powershell
   # Windows (PowerShell)
   $env:CUENTASCLARAS_DATABASE_PATH = "data/demo.db"
   python run.py --demo
   ```

   ```bash
   # macOS y Linux
   CUENTASCLARAS_DATABASE_PATH=data/demo.db python3 run.py --demo
   ```

## Documentación de la API

Con la aplicación en marcha, la documentación interactiva está en <http://127.0.0.1:8000/docs>. Lista los 14 endpoints, con sus cuerpos de petición, sus respuestas y sus errores, y permite probarlos desde el navegador. Es la única página de la aplicación que carga recursos de internet. El esquema que la alimenta está en `/openapi.json`.

Convenciones de la API:

- Todas las rutas cuelgan de `/api/v1`; peticiones y respuestas van en JSON.
- El dinero viaja siempre como entero de centavos (`amount_cents`): $1.00 son `100`. Solo la interfaz convierte a pesos.
- Las fechas viajan como texto `AAAA-MM-DD`.
- Todos los errores tienen el mismo formato, con mensajes en español:

  ```json
  {
    "error": {
      "code": "validation_error",
      "message": "Los datos enviados no son válidos.",
      "details": [
        {"field": "amount_cents", "message": "Debe ser un entero entre 1 y 99999999."}
      ]
    }
  }
  ```

## Endpoints

Lista obtenida de `/openapi.json` con la aplicación en ejecución. Todos pueden responder además 500.

| N.º | Método y ruta | Función | Éxito | Errores |
| --- | --- | --- | --- | --- |
| 1 | `GET /api/v1/health` | Estado del servicio | 200 | — |
| 2 | `GET /api/v1/roommates` | Lista de roomies | 200 | — |
| 3 | `POST /api/v1/roommates` | Alta de roomie | 201 | 409, 422 |
| 4 | `PATCH /api/v1/roommates/{roommate_id}` | Cambio de nombre | 200 | 404, 409, 422 |
| 5 | `DELETE /api/v1/roommates/{roommate_id}` | Eliminación de roomie | 204 | 404, 409, 422 |
| 6 | `GET /api/v1/expenses` | Lista de gastos, con filtros | 200 | 400, 422 |
| 7 | `POST /api/v1/expenses` | Alta de gasto | 201 | 400, 422 |
| 8 | `PATCH /api/v1/expenses/{expense_id}` | Edición de gasto | 200 | 400, 404, 422 |
| 9 | `DELETE /api/v1/expenses/{expense_id}` | Eliminación de gasto | 204 | 404, 422 |
| 10 | `GET /api/v1/payments` | Lista de pagos | 200 | — |
| 11 | `POST /api/v1/payments` | Alta de pago | 201 | 400, 422 |
| 12 | `DELETE /api/v1/payments/{payment_id}` | Eliminación de pago | 204 | 404, 422 |
| 13 | `GET /api/v1/balances` | Saldos y pagos sugeridos | 200 | — |
| 14 | `GET /api/v1/summary` | Total gastado y total por categoría | 200 | — |

Filtros de `GET /api/v1/expenses`, todos opcionales y combinables: `category`, `paid_by_id`, `participant_id`, `date_from` y `date_to`.

Fuera de la API, el servidor atiende `/` (interfaz), `/static/` (sus archivos), `/docs` y `/openapi.json`.

## Estructura del proyecto

```text
run.py                  Arranque: python run.py [--check] [--no-browser] [--demo]
requirements.txt        Dependencias con versión fija
README.md               Esta guía
.env.example            Ejemplo de configuración
app/
  main.py               Fábrica create_app(); sirve también la interfaz
  config.py             Configuración: ruta de la base de datos, host y puerto
  database.py           Motor, sesiones y creación de tablas
  clock.py              Reloj inyectable («hoy»)
  models.py             Modelos: tablas y relaciones (SQLAlchemy)
  schemas.py            Esquemas: validación de peticiones y respuestas (Pydantic)
  calculations.py       Cálculos puros: reparto, saldos, pagos sugeridos y totales
  errors.py             Excepciones de dominio
  demo_data.py          Datos de demostración
  services/             Servicios: reglas de negocio, un módulo por recurso
  api/                  API: rutas, dependencias y manejadores de error
  static/               Interfaz: index.html, styles.css, app.js y favicon.svg
data/                   Archivo SQLite, creado al arrancar
tests/                  Vacía en esta actividad
docs/                   PRD_REQUISITOS.md y BITACORA.md
```

Capas y sentido de las dependencias: la interfaz solo conoce la API; la API llama a los servicios; los servicios usan los modelos, los cálculos y el reloj, y no dependen de FastAPI; los cálculos son funciones puras que no dependen de ninguna otra capa.

Pila: Python, FastAPI, SQLAlchemy sobre SQLite y Pydantic; la interfaz es HTML, CSS propio y JavaScript nativo, sin frameworks ni recursos externos.

## Qué se verificó y qué no

Verificado por ejecución:

- **Sistema y Python:** Windows 11 con Python 3.14.4.
- **Arranque desde cero:** en una copia limpia del proyecto (sin `.venv`, sin base de datos y sin `.env`), en Windows 11 con Python 3.14.4, `python run.py --check` creó el entorno, instaló las dependencias y terminó con «Comprobación superada» en 21 segundos; el tiempo depende de la conexión y del equipo.
- **Navegadores:** Chromium, con un navegador automatizado, y Firefox, con el motor Firefox 150 automatizado (Playwright).
- **API:** peticiones reales contra el servidor, incluidos casos límite de entrada, sin ninguna respuesta 500 imprevista.
- **Datos de demostración:** carga sobre una base vacía, con los saldos, pagos sugeridos y resumen de arriba comprobados contra la API; repetición sin duplicar datos; base con datos sin modificar; `--demo` combinado con `--check`.

Sin verificar:

- **macOS y Linux.** `run.py` está escrito para los tres sistemas, pero solo se ha ejecutado en Windows.
- **Python 3.11, 3.12 y 3.13.** La versión mínima sale de los metadatos de las dependencias, no de una ejecución.
- **Lectores de pantalla.** La región de avisos de la interfaz está marcada para que un lector de pantalla la anuncie, pero no se ha comprobado con uno real.

El proyecto no incluye pruebas automáticas: no forman parte de esta actividad y la carpeta `tests/` está vacía. Toda la verificación se hizo ejecutando la aplicación y está descrita en `docs/BITACORA.md`.

## Limitaciones conocidas

- **Un pago sugerido puede superar el máximo de la API.** Cada monto admite hasta $999,999.99 (99 999 999 centavos). Si una deuda supera esa cifra, el botón «Registrar este pago» falla con el mensaje «Debe ser un entero entre 1 y 99999999.». Hay que registrar la deuda a mano, en varios pagos menores.
- **Región de avisos sin verificar con un lector de pantalla real.**
- **Sin migraciones.** Al arrancar solo se crean las tablas que falten. Si cambia el modelo de datos, hay que borrar a mano el archivo de la base de datos.
- **Sin cuentas ni contraseñas.** Quien abre la aplicación puede hacer todo. Está pensada para `127.0.0.1`; no la expongas a una red.
- **Un solo hogar y una sola moneda.** El reparto es siempre a partes iguales; no hay repartos por porcentaje, gastos recurrentes ni archivos adjuntos.
- **Los pagos no se editan.** Para corregir uno, se elimina y se registra de nuevo.
- **Sin paginación ni búsqueda por texto** en los listados.
- **Carga de demostración interrumpida.** Los datos se validan todos antes de guardar, pero cada registro se guarda por separado. Si la carga fallara a medias al guardar, la base quedaría con datos parciales; la consola lo avisa e indica cómo volver a una base vacía.
- **Cabecera `Allow` incompleta.** En una respuesta 405, la cabecera `Allow` puede no listar todos los métodos que admite la ruta.
- **`/docs` necesita internet**, porque carga sus recursos de fuera; el resto de la aplicación no.
- **Consola del navegador.** Si el servidor se detiene con la página abierta, la página muestra un aviso y se recupera sola, pero cada consulta fallida deja una línea de error en la consola del navegador: la escribe el propio navegador.
