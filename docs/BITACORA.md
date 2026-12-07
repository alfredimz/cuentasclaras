# Bitácora de CuentasClaras

Registro cronológico del proyecto. Cada paso tiene una entrada con su número y su fecha, y cuatro apartados fijos: la petición resumida del responsable del producto, lo que hizo el asistente, las decisiones tomadas y los problemas resueltos. Las entradas nuevas se añaden al final.

## Paso 0 — Reglas de trabajo y apertura de la bitácora (2026-12-06)

### Petición resumida

Dejar por escrito las reglas de trabajo que rigen toda la conversación y abrir la bitácora del proyecto, sin definir todavía el producto, la estructura de carpetas ni las dependencias.

### Lo que se hizo

- Se comprobó que la carpeta de trabajo estaba vacía antes de escribir.
- Se entregó un plan de tres puntos y cinco preguntas con opciones numeradas y recomendación, y se esperó la respuesta.
- Se creó `CLAUDE.md` con las nueve reglas de trabajo y la sección «Estado actual».
- Se creó `docs/BITACORA.md` con esta primera entrada.
- Se verificó el resultado leyendo ambos archivos desde el disco y listando la carpeta.

### Decisiones

Del responsable del producto:

- La bitácora se actualiza al final de cada paso, como parte del propio paso. Queda como regla 9 de `CLAUDE.md`, junto con la actualización de «Estado actual».
- «Estado actual» contiene el último paso completado, el siguiente paso pendiente de indicación y las decisiones vigentes.
- Cada entrada de la bitácora lleva número de paso y fecha, en orden cronológico, con cuatro apartados fijos.
- Las reglas se redactan como instrucciones dirigidas al asistente, conservando el sentido y el orden del contrato original.
- La verificación de este paso consiste en mostrar el contenido de ambos archivos leído desde el disco y la salida de un comando de listado de la carpeta.
- El proyecto se llama CuentasClaras, aunque la carpeta se llame `actividad1`. La descripción funcional queda pendiente hasta el Paso 1.

Restricciones válidas solo para este paso, que por eso no figuran en `CLAUDE.md`:

- No crear ningún archivo distinto de `CLAUDE.md` y `docs/BITACORA.md`.
- No definir todavía el producto, la estructura de carpetas ni las dependencias.
- No escribir ningún archivo antes de recibir la respuesta a las preguntas.

Del asistente, en puntos no listados por el responsable del producto:

- `CLAUDE.md` incluye un párrafo previo a las reglas que recoge la prohibición del modo agente desatendido y la aprobación de cada edición y cada comando, porque procede del contexto del encargo y no de las ocho reglas numeradas.
- Las fechas se escriben en formato ISO (`AAAA-MM-DD`).
- Las entradas nuevas de la bitácora se añaden al final del archivo.
- Dentro del apartado de decisiones se distingue quién tomó cada una.

### Problemas resueltos

Ninguno en este paso.

## Paso 1 — Documento de requisitos (2026-12-06)

### Petición resumida

Redactar `docs/PRD_REQUISITOS.md`, el contrato de todo el desarrollo de CuentasClaras, preguntando antes cada regla de negocio que el encargo no cerrara. Sin escribir código ni crear la estructura de carpetas.

### Lo que se hizo

- Se plantearon 18 preguntas con opciones numeradas y recomendación, agrupadas en dinero y reparto, roomies, gastos, saldos y pagos, y API y errores. No se escribió nada hasta recibir la respuesta.
- Se redactó `docs/PRD_REQUISITOS.md` (versión 1.0) con siete secciones: descripción y alcance, 18 requisitos funcionales con criterios de aceptación, 12 requisitos no funcionales, modelo de datos, API, arquitectura y supuestos.
- Se entregó al responsable del producto una tabla que relaciona sus 25 decisiones con el apartado del PRD donde quedó cada una.
- Se actualizó «Estado actual» en `CLAUDE.md` y se añadió allí la referencia al PRD como contrato.
- Se verificó el resultado listando la carpeta y contando en el PRD los requisitos funcionales, los no funcionales, los endpoints y los supuestos.

### Decisiones

Del responsable del producto (25, numeradas como en su respuesta):

1. Pesos mexicanos; el dinero es siempre un entero de centavos (`amount_cents`), también en la API. Solo la interfaz convierte a pesos.
2. Monto entero entre 1 y 99 999 999 centavos.
3. Centavos sobrantes de uno en uno por identificador ascendente; las partes se calculan, no se guardan.
4. Quien paga no tiene que ser participante.
5. Se permite un gasto cuyo único participante es quien pagó; basta un participante y que no haya repetidos.
6. Nombre de 1 a 40 caracteres, único sin distinguir mayúsculas y distinguiendo acentos.
7. Sin baja lógica: un roomie se elimina de verdad y solo si no tiene movimientos (409 si los tiene). Gastos y pagos también se borran de forma definitiva.
8. No hay estado «inactivo»; al eliminar un roomie su nombre queda libre.
9. Sin máximo de roomies y sin mínimo de dos para registrar un gasto.
10. Concepto de 1 a 100 caracteres; categoría obligatoria de la lista cerrada.
11. Fecha `AAAA-MM-DD`, nunca futura y sin límite inferior; opcional en la API (hoy por defecto); «hoy» llega por un reloj inyectable. Igual para los pagos.
12. Filtros por categoría, quién pagó, participante y rango de fechas, combinables; orden por fecha descendente; sin paginación ni búsqueda por texto.
13. Pagos sugeridos con algoritmo voraz, empates por identificador ascendente, como máximo n − 1 pagos y sin prometer el mínimo absoluto; con botón para registrar cada uno.
14. Pagos entre dos roomies distintos: se registran, se listan y se eliminan, sin editar.
15. El monto de un pago puede superar la deuda.
16. Resumen de todo el historial, sin filtros, con las cinco categorías siempre; los pagos no cuentan como gasto.
17. Códigos 200, 201, 204, 400, 404, 409, 422 y 500, y formato único de error con `code`, `message` y `details`.
18. Prefijo `/api/v1` y exactamente 14 endpoints; la interfaz en `/`.
19. Fórmula del saldo; positivo significa «le deben»; los saldos suman cero.
20. Documentación interactiva activa en `/docs`, única página que puede cargar recursos de internet.
21. Servicios sin dependencia de FastAPI, con excepciones de dominio traducidas por manejadores globales; cálculos como funciones puras en un módulo propio.
22. Fábrica `create_app()`, sesión inyectable, atributos `data-testid`; la base de datos se crea sola, sin migraciones.
23. Arranque con `python run.py` y datos de demostración con `python run.py --demo`.
24. Sin pruebas automáticas en esta actividad; solo se deja la carpeta `tests/`.
25. Identificadores enteros autoincrementales y campos de la API en inglés.

Recomendaciones del asistente que el responsable del producto no aceptó: montos decimales en la API, tope de 999 999.99, rechazo del gasto con único participante igual a quien paga, unicidad del nombre sin distinguir acentos, baja lógica con saldo en cero, mínimo de dos roomies, resumen con rango de fechas y 409 para toda regla de negocio.

Del asistente: los 26 supuestos de la sección 7 del PRD. Los que más condicionan el desarrollo son:

- Reparto de errores entre 422 y 400: lista de participantes vacía o con repetidos es 422; un roomie inexistente en el cuerpo es 400 y solo el de la ruta es 404.
- Ante varios incumplimientos se informa de uno solo, con prioridad 422, 404, 400, 409.
- La edición de un gasto es parcial y exige al menos un campo.
- La respuesta de un gasto incluye sus partes calculadas y la de saldos incluye los nombres.
- Los datos de demostración solo se cargan sobre una base de datos vacía.
- Las eliminaciones se confirman dentro de la página, sin diálogos nativos del navegador.
- Servidor en `127.0.0.1:8000`, entorno virtual `.venv` y archivo SQLite en `data/`.

### Problemas resueltos

- **Conteo erróneo de endpoints en la verificación.** La primera comprobación devolvió 26 endpoints en lugar de 14. La causa estaba en el comando y no en el PRD: el patrón de búsqueda coincidía también con las 12 filas de la tabla de códigos de error, que empiezan igual (un número y un texto entre acentos graves). Se repitió con un patrón que exige el método HTTP y el prefijo `/api/v1`, y el resultado fue 14, con las rutas esperadas.

## Paso 2 — Dependencias y entorno virtual (2026-12-06)

### Petición resumida

Fijar las dependencias mínimas que exige el PRD, con versiones comprobadas por ejecución, e instalarlas en un entorno virtual `.venv` dentro de la carpeta, sin tocar el Python global, sin dependencias de pruebas y sin escribir código de la aplicación.

### Lo que se hizo

- Se comprobó por ejecución el entorno del equipo: Python 3.14.4 de 64 bits, único intérprete instalado, con pip 26.0.1.
- Se consultó en PyPI, con `pip index versions`, la última versión publicada de cada paquete candidato.
- Se simuló la instalación conjunta con `pip install --dry-run --ignore-installed --only-binary=:all:`: código de salida 0, con 4 paquetes directos y 11 transitivos, todos con rueda disponible para Python 3.14 en Windows de 64 bits.
- Se presentó la tabla de dependencias y cinco preguntas, y se esperó la respuesta.
- Se creó `requirements.txt` con los 15 paquetes en versión exacta, en dos bloques: directas y transitivas.
- Se creó `.venv` con `python -m venv .venv` y se instaló con `.venv\Scripts\python.exe -m pip install -r requirements.txt`. Código de salida 0.
- Se verificó con `pip list` (15 paquetes más pip), `pip check` («No broken requirements found.») y la importación de los cuatro paquetes directos y de `sqlite3` (SQLite 3.50.4).
- Se leyó el campo Requires-Python de los 15 paquetes instalados y se calculó la versión mínima común: 3.11.
- Se actualizó el RNF-02 del PRD con ese dato, con autorización expresa del responsable del producto.

### Decisiones

Del responsable del producto:

- `uvicorn` sin extras.
- Versiones: fastapi 0.165.2, uvicorn 0.55.0, sqlalchemy 2.1.10 y pydantic 2.14.4.
- `pydantic` figura como dependencia directa.
- Las 11 transitivas van en `requirements.txt` como líneas activas con versión exacta, en un bloque aparte identificado con un comentario.
- No se actualiza pip dentro de `.venv`.
- El RNF-02 del PRD pasa a decir «Python 3.11 o superior; verificado únicamente en 3.14.4», a partir del campo Requires-Python de los paquetes instalados.

Del asistente, en puntos no listados:

- No se añade ningún paquete para SQLite ni para servir archivos estáticos: bastan el módulo `sqlite3` de Python y lo que ya incluye FastAPI.
- Los comandos usan directamente `.venv\Scripts\python.exe -m pip`, sin activar el entorno, para que no dependan de la política de ejecución de scripts de PowerShell y no haya duda de qué intérprete se usa.
- La simulación previa se hizo con `--only-binary=:all:` para garantizar que ningún paquete necesita compilador.
- El cambio en el PRD se limita al RNF-02; el número de versión del documento sigue en 1.0, porque la autorización solo cubría ese requisito.

Versión mínima de Python, dato a dato. Exigen 3.11: `annotated-doc`, `fastapi`, `SQLAlchemy`, `starlette` y `uvicorn`. Exigen 3.10: `annotated-types`, `anyio`, `click`, `idna`, `opentelemetry-api`, `pydantic`, `pydantic_core` y `typing-inspection`. Exige 3.9: `typing_extensions`. Exige 3.8: `h11`. Ninguno declara límite superior.

Límites de ese dato:

- Sale de los metadatos de los paquetes; la instalación solo se probó en Python 3.14.4 sobre Windows de 64 bits.
- En otra versión de Python o en otro sistema, pip podría necesitar algún paquete transitivo adicional que aquí no hizo falta y que, por tanto, no está fijado.

### Problemas resueltos

- **Código de salida 255 al consultar versiones.** El comando `pip index versions` se canalizó hacia `Select-Object -First 2` para recortar la salida, y PowerShell cortó el proceso al alcanzar las dos líneas. Los datos llegaron completos y no afectó al resultado.
- **Archivo temporal fuera de la carpeta.** La simulación de instalación escribió su informe en la carpeta `%TEMP%` del sistema y se borró al terminar. No se instaló nada fuera de `.venv`: el listado del pip global no contiene ninguno de los paquetes directos y conserva sus propias versiones de `idna` (3.20) y `typing_extensions` (4.15.0), distintas de las del entorno.

## Paso 3 — Estructura del proyecto y aplicación mínima (2026-12-06)

### Petición resumida

Crear la estructura del proyecto que define el PRD y una aplicación mínima que arranque y responda en el endpoint de salud, con `.gitignore`, `.env.example`, módulo de configuración con valores por defecto, fábrica `create_app()` y `/docs` activa. Sin modelos, esquemas, servicios ni otros endpoints, y sin dejar el servidor en ejecución.

### Lo que se hizo

- Se entregó el plan con los archivos previstos y el apartado del PRD que cumple cada uno, más siete preguntas, y se esperó la respuesta.
- Se crearon `.gitignore` y `.env.example`.
- Se creó `app/config.py`: lector propio de `.env` con la biblioteca estándar, tres variables con prefijo `CUENTASCLARAS_`, validación y errores en español.
- Se creó `app/main.py` con la fábrica `create_app()`, que registra las rutas bajo `/api/v1`, deja `/docs` activa y desactiva `/redoc`.
- Se crearon `app/api/__init__.py` y `app/api/health.py` con `GET /api/v1/health`.
- Se crearon `app/__init__.py` y `app/services/__init__.py` como paquetes.
- Se creó `run.py`, que arranca el servidor e imprime la dirección.
- Se crearon las carpetas `app/static/`, `data/` y `tests/`, cada una con un `.gitkeep`.
- Se cambió la redacción del RNF-01 del PRD, con autorización expresa.
- Se verificó arrancando el servidor sin `.env` y sin base de datos: `GET /api/v1/health` respondió 200 con `{"status":"ok"}`, `/docs` y `/openapi.json` respondieron 200 y `/redoc` respondió 404. Después se detuvo el servidor y se comprobó que el puerto 8000 quedaba libre y que no había ningún proceso del proyecto en ejecución.
- Se probó la configuración: puerto no numérico y puerto fuera de rango detienen el arranque con mensaje en español y código de salida 1; la prioridad entorno, `.env`, valor por defecto se cumple; una línea mal formada en `.env` se señala con su número de línea.

### Decisiones

Del responsable del producto:

- No se crean archivos sin contenido real: cada módulo nace en el paso que le da contenido.
- Lector propio de `.env` en `app/config.py`, sin dependencias nuevas.
- Tres variables con prefijo `CUENTASCLARAS_` (host, puerto y ruta de la base de datos). Prioridad: variable de entorno real, después `.env`, después valor por defecto. Un valor inválido detiene el arranque con un mensaje claro en español.
- Cambio en el PRD: el RNF-01 pasa a decir «Por defecto escucha solo en `127.0.0.1`, en el puerto 8000; ambos son configurables». Resuelve la tensión con la sección 6.3, que ya incluía host y puerto en la configuración. No se cambió nada más del PRD.
- La base de datos no se toca en este paso.
- `.gitkeep` en `app/static/`, `data/` y `tests/`, para que las carpetas vacías no se pierdan al comprimir o subir el proyecto.
- `/redoc` desactivada y `/docs` activa.
- `run.py` arranca sin opciones; `--demo` se añadirá en su paso.

Del asistente, en puntos no listados:

- El `.env` se busca en la carpeta del proyecto, no en la carpeta desde la que se lanza el comando. Una ruta de base de datos relativa también se interpreta desde la carpeta del proyecto.
- Un valor vacío en una variable se trata como inválido, no como «usar el valor por defecto».
- El lector de `.env` admite comentarios, líneas en blanco y valores entre comillas, y lee el archivo como UTF-8 con o sin marca de orden de bytes, porque el Bloc de notas de Windows puede añadirla.
- `create_app()` acepta la configuración como argumento opcional y la guarda en `app.state.settings`, para que una prueba pueda crear una instancia con otra configuración.
- La ruta de salud vive en su propio módulo y `app/api/__init__.py` reúne todas las rutas en un único enrutador, al que `create_app()` aplica el prefijo `/api/v1` una sola vez.
- `run.py` usa `argparse` aunque no tenga opciones, de modo que una opción desconocida se rechaza en lugar de ignorarse.
- `.gitignore` excluye también `__pycache__/` y los archivos auxiliares de SQLite.
- La versión de la aplicación que muestra `/docs` es 1.0.0.

### Problemas resueltos

- **El primer script de verificación no mostró las peticiones ni los códigos de respuesta.** La función auxiliar que las imprimía devolvía ese texto como parte de su resultado, y el script lo guardaba en una variable en lugar de mostrarlo. El servidor sí había respondido bien, como probaba su registro. Se repitió la verificación con un bucle sin función auxiliar y la salida mostró cada petición con su respuesta.
- **Detener el servidor requiere cerrar el árbol de procesos.** En Windows, `.venv\Scripts\python.exe` lanza el intérprete real como proceso hijo, así que detener solo el proceso lanzado dejaría el servidor vivo. Se detiene con `taskkill /PID <id> /T /F` y después se comprueba que el puerto está libre.

Pendiente conocido, que no corresponde a este paso: una ruta inexistente responde 404 con el formato de error por defecto de FastAPI. El formato único de la sección 5.3 del PRD llegará con los manejadores globales de error.

## Paso 4 — Arranque con un solo comando (2026-12-06)

### Petición resumida

Convertir `run.py` en el único comando de arranque, usando solo la biblioteca estándar: comprobar la versión de Python, crear `.venv` si falta, instalar las dependencias, arrancar el servidor y abrir el navegador, en Windows, macOS y Linux, con las opciones `--check` y `--no-browser`. Sin `--demo` y sin dejar el servidor en ejecución.

Antes de este paso llegó por error el encargo del Paso 5 (persistencia); el responsable del producto lo interrumpió y no se hizo nada con él.

### Lo que se hizo

- Se entregó el plan y siete preguntas, y se esperó la respuesta.
- Se reescribió `run.py` como lanzador. En orden: pone la consola en UTF-8, comprueba la versión de Python, prepara `.venv`, instala las dependencias si hace falta, lee host y puerto de `app/config.py`, comprueba que el puerto esté libre, arranca el servidor como proceso hijo con el Python de `.venv`, espera al endpoint de salud y abre el navegador.
- Se añadieron al PRD los criterios CA-18.6 a CA-18.9 y se reescribió la sección 6.5, con autorización expresa.
- Se borró `.venv`, con autorización expresa, para la prueba desde cero.
- Se verificó por ejecución, en Windows:
  - `python run.py --check` sin `.venv`: lo crea, instala y termina con «Comprobación superada» y código 0, en 18 segundos.
  - `python run.py --check` con todo instalado: no reinstala y termina igual, en 2 segundos.
  - Puerto ocupado y configuración inválida: última línea «Comprobación fallida: …» y código 1.
  - Huella alterada: reinstala. `.venv` sin su `python.exe`: avisa, lo recrea y reinstala.
  - Ayuda y opción desconocida, en español. Versión insuficiente, simulada con 3.10.12.
  - Arranque normal con `--no-browser` y arranque normal abriendo el navegador: el registro del servidor muestra las peticiones del navegador a `/docs` y `/openapi.json`.
  - Tras cada prueba, el puerto 8000 quedó libre y no quedó ningún proceso del servidor.
- Se comprobó que `run.py` se analiza con la gramática de Python 3.6.

### Decisiones

Del responsable del producto:

- Las dependencias se dan por instaladas si la huella de `requirements.txt` guardada dentro de `.venv` coincide; se reinstala solo si falta o si el archivo cambió.
- Un `.venv` dañado se recrea automáticamente, con aviso por consola.
- El navegador abre `/docs` mientras no exista la interfaz y pasará a `/` en el paso de la interfaz. Se abre solo después de que responda el endpoint de salud.
- Se autoriza borrar `.venv` para la prueba desde cero.
- Cambio en el PRD: cuatro criterios nuevos en RF-18 (CA-18.6 a CA-18.9) y sección 6.5 reescrita.
- Salida de pip silenciosa; su detalle solo se muestra si falla.
- `run.py` usa sintaxis válida desde Python 3.6, para poder mostrar el aviso de versión insuficiente.
- Todos los mensajes de `run.py` van en español, incluidos la ayuda y el error de opción desconocida.
- Con `--check`, la última línea es exactamente «Comprobación superada» y el código es 0; si falla, la última línea indica qué falló y el código es 1.

Del asistente, en puntos no listados:

- Se prescinde de `argparse` y las opciones se interpretan con código propio, porque es la forma de que la ayuda y todos los errores salgan en español.
- Cualquier fallo, también una opción desconocida, termina con código de salida 1.
- La huella es el SHA-256 de `requirements.txt` y se guarda en `.venv/cuentasclaras-requirements.sha256`; así desaparece sola si `.venv` se borra o se recrea.
- Un `.venv` se considera utilizable si su Python arranca, es 3.11 o superior y tiene pip.
- El puerto se considera ocupado si algo acepta conexiones en él. Si el servidor no logra arrancar por otro motivo, se detecta porque el proceso hijo termina.
- El servidor se lanza con `python -m uvicorn app.main:create_app --factory` y el Python de `.venv`. Se espera al endpoint de salud un máximo de 30 segundos y se exige el estado 200 con el cuerpo exacto que define el PRD.
- La consulta al endpoint de salud ignora los proxies configurados en el sistema.
- Para detener el servidor en Windows se cierra el árbol de procesos con `taskkill /T /F`; en macOS y Linux se envía la señal de terminación y, si no basta en 10 segundos, se fuerza.
- Con host `0.0.0.0`, la dirección que se muestra y se abre es `127.0.0.1`.
- Los procesos hijos se lanzan con la salida en UTF-8.
- Los registros del servidor (líneas `INFO:` de uvicorn) se dejan visibles y en inglés: no son mensajes de `run.py` y sirven como evidencia de las peticiones.
- No se actualizó la línea de `run.py` en el esquema de carpetas de la sección 6.3 del PRD, que sigue diciendo `python run.py [--demo]`, porque la autorización cubría RF-18 y la sección 6.5.

Límites de la verificación:

- Solo se ejecutó en Windows. El código para macOS y Linux sigue la documentación de la biblioteca estándar, pero no está probado por ejecución.
- La parada con Ctrl+C no se pudo probar desde la sesión del asistente; en las pruebas el servidor se detuvo cerrando el árbol de procesos.
- La versión insuficiente de Python se probó llamando a la función de comprobación con una versión simulada, porque en el equipo solo hay Python 3.14.4.

### Problemas resueltos

- **Mensajes de `argparse` en inglés.** La ayuda y el error de opción desconocida salían en inglés porque los genera la biblioteca estándar. Se resolvió interpretando las opciones con código propio.
- **Acentos en la salida capturada.** Para ver bien los acentos al capturar la salida desde PowerShell hubo que indicar a PowerShell que la leyera como UTF-8 (`[Console]::OutputEncoding`). Afecta solo a la captura durante la verificación; en una consola interactiva no hace falta.

## Paso 5 — Capa de persistencia (2026-12-06)

### Petición resumida

Implementar la capa de persistencia: modelos de SQLAlchemy exactamente según el modelo de datos del PRD, motor, sesión inyectable y creación automática de las tablas al arrancar, sin migraciones, sin coma flotante para el dinero y sin guardar las partes de los gastos. Sin esquemas, servicios ni endpoints.

### Lo que se hizo

- Se entregó el plan y seis preguntas, y se esperó la respuesta.
- Se creó `app/models.py` con los modelos `Roommate`, `Expense` y `Payment` y la tabla `expense_participants`.
- Se creó `app/database.py` con el motor de SQLite (claves foráneas activadas en cada conexión), la fábrica de sesiones y la creación de tablas.
- Se creó `app/api/dependencies.py` con la dependencia `get_session`.
- Se cambió `app/main.py`: `create_app()` crea el motor y las tablas y guarda `engine` y `session_factory` en `app.state`; al detener el servidor se liberan las conexiones.
- Se hicieron los dos arreglos pendientes del Paso 4, con autorización expresa: la línea de `run.py` en el esquema de la sección 6.3 del PRD lista ahora `--check`, `--no-browser` y `--demo`, y se borró la carpeta `__pycache__` de la raíz.
- Se verificó arrancando una vez con `python run.py --check`, sin base previa: se creó `data/cuentasclaras.db` con las cuatro tablas del PRD, y se leyeron de la propia base sus columnas, claves y restricciones.
- En una base temporal fuera del proyecto, borrada al terminar, se comprobó que:
  - la carpeta y el archivo se crean si no existen;
  - las 13 operaciones inválidas probadas se rechazan (montos fuera de rango, categoría fuera de lista, roomies inexistentes, `name_key` repetido, participante repetido, pago a sí mismo, concepto ausente y borrado de un roomie con movimientos);
  - volver a crear la aplicación sobre la misma base conserva todas las filas;
  - borrar un gasto borra sus participantes;
  - un identificador borrado no se reutiliza.
- Un segundo arranque sobre `data/cuentasclaras.db` no modificó el archivo, que queda creado y vacío.

### Decisiones

Del responsable del producto:

- Las tablas se crean dentro de `create_app()`, no en un evento de arranque.
- Solo las restricciones que lista el PRD; las longitudes las validarán los esquemas y los servicios. Sin índices adicionales.
- Al arrancar se crean solo las tablas que falten y nunca se toca una existente. Si el modelo cambia, hay que borrar a mano el archivo de la base de datos. Queda documentado en `app/database.py` y en `CLAUDE.md`.
- Si la carpeta de la base de datos no existe, se crea automáticamente.
- Sin base de datos en memoria: las pruebas de la segunda actividad usarán un archivo temporal, pasando otra ruta a `create_app()`.
- Las pruebas de restricciones y de conservación de datos se hacen en una base temporal que se borra al terminar; `data/cuentasclaras.db` queda creada y vacía.
- Cambio en el PRD: solo la línea de `run.py` en el esquema de la sección 6.3.

Del asistente, en puntos no listados:

- `expense_participants` es una tabla de asociación sin modelo propio, porque no tiene más datos que sus dos claves.
- Las restricciones tienen nombres estables (por ejemplo, `ck_expenses_amount_cents_range`), para que un error de la base indique cuál se incumplió.
- Los identificadores usan `AUTOINCREMENT` de SQLite, que es lo que impide reutilizar uno borrado.
- Las claves foráneas hacia `roommates` usan `ON DELETE RESTRICT`; la de `expense_participants` hacia `expenses` usa `ON DELETE CASCADE`.
- La lista de categorías y los límites de monto y de longitud se definen una sola vez, como constantes de `app/models.py`, para que esquemas y servicios los reutilicen.
- La columna `category` se declara como texto de 9 caracteres, la longitud de la categoría más larga.
- `app/database.py` no depende de FastAPI; la dependencia `get_session` vive en `app/api/dependencies.py`.
- Las sesiones no vuelcan cambios automáticamente antes de cada consulta ni invalidan los objetos al confirmar, para que los servicios controlen cuándo se escribe y puedan devolver objetos ya confirmados.
- La sesión solo se abre y se cierra en la dependencia; confirmar o deshacer cambios será tarea de los servicios.
- El motor se crea por aplicación y no como variable global del módulo, de modo que dos aplicaciones creadas con `create_app()` no comparten base de datos.
- `name_key` es solo una columna en este paso; calcularla a partir del nombre llegará con el servicio de roomies.
- Si la carpeta de la base de datos no se puede crear, se lanza un error de configuración con mensaje en español.

### Problemas resueltos

Ninguno en este paso: todo funcionó a la primera ejecución.

## Paso 6 — Módulo de cálculos puros (2026-12-06)

### Petición resumida

Implementar el módulo de cálculos puros (reparto a partes iguales, saldos y pagos sugeridos), solo con enteros de centavos y sin importar FastAPI, SQLAlchemy ni los modelos. Verificar desde la consola tres casos cuyo resultado esperado calculó el responsable del producto, que actúan como oráculo. Sin archivos de prueba y sin tocar la API.

### Lo que se hizo

- Se entregó el plan y seis preguntas, y se esperó la respuesta.
- Se creó `app/calculations.py` con:
  - `split_equally`, que reparte un importe entre los participantes;
  - `compute_balances`, que calcula el saldo de cada roomie;
  - `suggest_payments`, que propone los pagos que saldan las cuentas;
  - las clases de datos inmutables `ExpenseEntry`, `PaymentEntry` y `SuggestedPayment`;
  - la excepción `CalculationError`, que hereda de `ValueError`.
- Se verificó desde la consola, pasando el código de comprobación por la entrada estándar de Python, sin crear archivos en el proyecto.

Resultados contra el oráculo del responsable del producto, 3 de 3:

| Caso | Esperado | Obtenido | Veredicto |
| --- | --- | --- | --- |
| (a) 100000 centavos entre 1, 2 y 3 | 33334, 33333, 33333 | 33334, 33333, 33333 | COINCIDE |
| (b) Ana paga 100000 repartido entre Ana, Luis y Sofía | +66666, −33333, −33333; suma cero | +66666, −33333, −33333; suma 0 | COINCIDE |
| (c) Pagos sugeridos con esos saldos | Luis → Ana 33333; Sofía → Ana 33333 | Luis → Ana 33333; Sofía → Ana 33333 | COINCIDE |

Rechazos del punto 8 del encargo, 10 de 10: participantes vacíos, participantes repetidos, importe negativo, importe cero, importes `100.5`, `100.0`, `"100"` y `True`, saldos que no suman cero y saldo no entero.

Comprobaciones del asistente, que no forman parte del oráculo:

- Nueve ejemplos, entre ellos los del PRD (CA-06.4, CA-10.5, CA-11.6 y CA-11.7), quien paga sin participar, único participante igual a quien pagó, pago mayor que la deuda y empate entre acreedores: todos coinciden.
- Ocho rechazos del cálculo de saldos: roomie fuera de la lista como pagador, participante o receptor; pago a sí mismo; monto de pago cero o no entero; lista de roomies con repetidos; gasto sin participantes.
- 36 000 repartos (importes de 1 a 3000 entre 1 y 12 participantes): la suma es el importe, la salida va por identificador ascendente, las partes difieren como máximo en 1 centavo, los sobrantes van a los identificadores menores y el resultado no depende del orden de entrada.
- 3000 hogares aleatorios de hasta 9 roomies: los saldos suman cero, los argumentos no se modifican, el resultado es determinista, hay como máximo n − 1 pagos sugeridos y, al registrarlos, todos los saldos quedan en cero.
- El módulo solo importa `__future__`, `collections.abc` y `dataclasses`; no usa `float`, `Decimal`, división real ni estado global.
- `python run.py --check` terminó con «Comprobación superada».

### Decisiones

Del responsable del producto:

- En este paso solo reparto, saldos y pagos sugeridos; los totales del resumen se añadirán a este mismo módulo en el paso del resumen.
- El reparto rechaza también el importe cero. El máximo de 99 999 999 no se impone aquí: es regla de los esquemas.
- Excepción propia `CalculationError`, definida en `app/calculations.py` y heredera de `ValueError`.
- Clases de datos pequeñas e inmutables definidas en el propio módulo; saldos y partes como diccionarios de identificador a centavos, ordenados por identificador ascendente sea cual sea el orden de entrada.
- El cálculo de saldos rechaza los datos incoherentes: roomie ausente de la lista, pago a sí mismo, monto de pago que no sea un entero positivo y lista de roomies con repetidos.
- Los pagos sugeridos rechazan saldos que no suman cero o que no son enteros; los saldos en cero se ignoran y, si todos lo están, el resultado es una lista vacía.
- Toda la verificación se hace desde la consola, sin archivos de prueba, presentando por separado los tres casos del oráculo y las comprobaciones del asistente.

Del asistente, en puntos no listados:

- `True` y `False` no se aceptan como enteros, aunque Python los trate como tales.
- Los identificadores también deben ser enteros; uno que no lo sea se rechaza.
- `ExpenseEntry` convierte la lista de participantes en una tupla al crearse, para que el objeto sea de verdad inmutable.
- Los pagos sugeridos se devuelven en el orden en que el algoritmo los genera.
- Las clases de datos llevan solo lo que el cálculo necesita (identificadores e importes), no nombres ni fechas; los nombres los añadirá el servicio de saldos.
- Los mensajes de `CalculationError` van en español, aunque no están pensados para el usuario: los servicios validarán antes de calcular, de modo que esta excepción solo debería aparecer por un error de programación.
- Las comprobaciones aleatorias usan una semilla fija, para que se puedan repetir con el mismo resultado.

### Problemas resueltos

Ninguno en este paso: los tres casos del oráculo coincidieron en la primera ejecución.

## Paso 7 — Roomies de punta a punta y manejo global de errores (2026-12-06)

### Petición resumida

Implementar el recurso de roomies completo (esquemas, servicio y los cuatro endpoints) y el manejo global de errores con el formato único del PRD, sustituyendo el manejador de validación por defecto de FastAPI. El servicio lanza excepciones de dominio y no conoce HTTP. Verificar con peticiones reales los casos 5 a 10 del contrato, que actúan como oráculo. Sin gastos, pagos, saldos ni resumen.

### Lo que se hizo

- Se entregó el plan y cuatro preguntas, y se esperó la respuesta.
- Se creó `app/errors.py` con las excepciones de dominio: la base, tres familias (regla incumplida, recurso inexistente y conflicto) y las tres de roomies.
- Se creó `app/schemas.py` con los esquemas de roomies y el del error único. El esquema limpia el nombre y exige de 1 a 40 caracteres.
- Se creó `app/services/roommates.py` con listar, crear, renombrar y eliminar, y el cálculo de `name_key`.
- Se creó `app/api/roommates.py` con los cuatro endpoints.
- Se creó `app/api/error_handlers.py` con los manejadores globales.
- Se cambiaron `app/api/__init__.py` y `app/main.py` para registrar las rutas y los manejadores.
- Se añadió al PRD el estado 405 y el código `method_not_allowed`, con autorización expresa.

Resultados contra el oráculo del responsable del producto, sobre la base real, 10 de 10:

| Caso | Esperado | Obtenido | Veredicto |
| --- | --- | --- | --- |
| 5. Crear Ana, Luis y Sofía | 201 cada uno, con identificadores 1, 2 y 3 | 201, 201 y 201, con identificadores 1, 2 y 3 | COINCIDE |
| 6. Crear «  ana  » | 409 | 409 `roommate_name_taken` | COINCIDE |
| 7. Nombre en blanco o solo con espacios | 422 | 422 y 422 `validation_error` | COINCIDE |
| 8. Sofía → «Sofía R.» → «Sofía» | 200 en ambos | 200 y 200 | COINCIDE |
| 9. Renombrar un identificador inexistente | 404 | 404 `roommate_not_found` | COINCIDE |
| 10. Listar | Ana (1), Luis (2) y Sofía (3) | Ana (1), Luis (2) y Sofía (3) | COINCIDE |

Al terminar, `data/cuentasclaras.db` contiene a Ana (1), Luis (2) y Sofía (3), como pidió el responsable del producto.

Comprobaciones del asistente, sobre una base temporal borrada al terminar, 33 de 33. No forman parte del oráculo:

- Nombres: «Sofia» y «Sofía» conviven; «SOFÍA» da 409; «  Ana   María  » se guarda como «Ana María»; 40 caracteres se aceptan y 41 dan 422; un roomie puede cambiar las mayúsculas de su propio nombre.
- Esquema: campo desconocido, nombre ausente, nombre no textual, JSON mal formado, cuerpo que no es un objeto e identificador no entero dan 422 con mensajes en español.
- Eliminación: 204 sin cuerpo; 404 si ya no existe; el nombre queda libre y el identificador no se reutiliza.
- Eliminación con movimientos: con un gasto y un pago insertados directamente en la base temporal, da 409 para quien pagó un gasto, quien participa, quien hizo un pago y quien lo recibió.
- Rutas y métodos: ruta inexistente y `/redoc` dan 404 `not_found`; método no permitido da 405 `method_not_allowed`; el endpoint de salud y `/docs` siguen igual.
- Error interno: tras eliminar una tabla de la base temporal con el servidor en marcha, la respuesta fue 500 `internal_error` sin traza ni detalles internos, y la traza quedó en la consola del servidor.

En ambas verificaciones el servidor se detuvo al terminar y el puerto 8000 quedó libre. La base real no cambió durante las comprobaciones adicionales.

### Decisiones

Del responsable del producto:

- Dos bases para la verificación: los casos 5 a 10 sobre la base real, que conserva a Ana (1), Luis (2) y Sofía (3) para los pasos siguientes; las comprobaciones adicionales, sobre una base temporal que se borra al terminar.
- Cambio en el PRD: fila 405 en la tabla 5.2 y fila `method_not_allowed` en la tabla 5.4.
- El 409 por eliminar un roomie con movimientos y el 500 se prueban con peticiones reales, solo sobre la base temporal y aparte del oráculo. En el 500 se comprueba que la respuesta no expone la traza.
- Primero los casos del oráculo, en su orden; después, en bloque separado, las comprobaciones adicionales.
- «Sofia» y «Sofía» son nombres distintos. Los códigos de estado se deciden únicamente en los manejadores de errores, nunca en los servicios.

Del asistente, en puntos no listados:

- Las excepciones de dominio no llevan código de estado: cada familia se registra con el suyo en `app/api/error_handlers.py`.
- La limpieza y la longitud del nombre se validan en el esquema (422); la unicidad y los movimientos, en el servicio (409). El servicio recibe el nombre ya limpio.
- Cuenta como espacio cualquier blanco, incluidos tabuladores y saltos de línea.
- El nombre se guarda en forma Unicode normalizada. `name_key` se obtiene con la conversión a minúsculas más completa de Python, que conserva los acentos.
- Si dos peticiones simultáneas crean el mismo nombre, la restricción de unicidad de la base lo impide y el servicio lo traduce al mismo error de nombre repetido.
- Los errores de validación propios usan un tipo con prefijo `cc_` y mensaje en español. Los tipos de error de Pydantic se traducen uno a uno; un tipo no previsto se muestra como «El valor no es válido.», nunca con su texto interno en inglés.
- En `details`, `field` es el nombre del campo sin el prefijo de la parte de la petición; para un cuerpo que no es JSON válido o no es un objeto, es `body`; para un parámetro de la ruta, su nombre.
- El mensaje general de un 422 es «Los datos enviados no son válidos.»; el de un 500, «Ocurrió un error interno. Inténtalo de nuevo.».
- Un roomie inexistente en la ruta responde con `details` vacío.
- La respuesta 405 conserva la cabecera que indica los métodos permitidos.
- Cada ruta declara sus errores para que `/docs` muestre el formato único en lugar del formato de validación por defecto de FastAPI.
- Las respuestas de error se construyen con el mismo esquema que se documenta, para que no puedan divergir.
- Existe un código de reserva, `http_error`, para cualquier error HTTP del framework distinto de 404 y 405. No está en el catálogo del PRD y ninguna prueba lo ha provocado; queda señalado al responsable del producto para que decida si se cataloga.

### Problemas resueltos

- **Fallo en un comando de inspección del asistente.** Para listar las rutas se recorrió `app.routes` leyendo `.path`, y en esta versión de FastAPI los enrutadores incluidos son objetos sin ese atributo (`AttributeError: '_IncludedRouter' object has no attribute 'path'`). El fallo estaba en el comando de comprobación, no en la aplicación. Se resolvió leyendo las rutas del esquema OpenAPI.

## Paso 8 — Gastos de punta a punta (2026-12-06)

### Petición resumida

Implementar el recurso de gastos completo (esquemas, servicio y los cuatro endpoints), con las partes calculadas por el módulo de cálculos y «hoy» recibido mediante el reloj inyectable. Verificar con peticiones reales los casos 4 a 11 del contrato, que actúan como oráculo. Sin coma flotante, sin pagos, saldos ni resumen.

### Lo que se hizo

- Se entregó el plan y cinco preguntas, y se esperó la respuesta.
- Se creó `app/clock.py` con el reloj inyectable.
- Se ampliaron `app/errors.py` (cuatro excepciones nuevas) y `app/schemas.py` (esquemas de gastos y tipos estrictos de monto, fecha, categoría e identificador).
- Se creó `app/services/expenses.py` con listar, crear, editar y eliminar.
- Se creó `app/api/expenses.py` con los cuatro endpoints.
- Se cambiaron `app/api/dependencies.py` (dependencia del reloj), `app/api/__init__.py`, `app/main.py` (reloj opcional en `create_app()`) y `app/api/error_handlers.py` (una traducción nueva).
- Se cambió el PRD en dos puntos, con autorización expresa.

Resultados contra el oráculo del responsable del producto, sobre la base real, 12 de 12:

| Caso | Esperado | Obtenido | Veredicto |
| --- | --- | --- | --- |
| 4. «Recibo de luz», 100000, servicios, pagó Ana, entre los tres | 201 con partes 33334, 33333 y 33333 | 201; partes 33334, 33333 y 33333 | COINCIDE |
| 5. «Despensa», 60000, despensa, pagó Luis, entre Luis y Sofía | 201 con partes 30000 y 30000 | 201; partes 30000 y 30000 | COINCIDE |
| 6. Fecha de mañana | 400 | 400 `future_date` | COINCIDE |
| 7. Participante inexistente | 400 | 400 `unknown_roommate` | COINCIDE |
| 8. Monto 0 | 422 | 422 `validation_error` | COINCIDE |
| 9. Filtros por categoría despensa y por quién pagó | Solo los gastos que cumplen el filtro | Cuatro consultas: despensa → «Despensa»; pagó Ana → «Recibo de luz»; despensa y pagó Luis → «Despensa»; despensa y pagó Ana → ninguno | COINCIDE |
| 10. Editar el monto de un gasto de prueba y eliminarlo | 200 y 204 | 200 (monto 2500, partes 1250 y 1250) y 204 | COINCIDE |
| 11. Estado final | Quedan solo los dos primeros gastos | Gastos 1 y 2 | COINCIDE |

Al terminar, la base real contiene a Ana (1), Luis (2) y Sofía (3), los gastos 1 y 2 con fecha 2026-12-06 y ningún pago. El identificador 3 de gastos quedó consumido por el gasto de prueba.

Comprobaciones del asistente, sobre una base temporal borrada al terminar, 74 de 74. No forman parte del oráculo:

- Altas válidas: fecha enviada, de hoy y de ayer; quien paga sin participar; único participante igual a quien pagó; 1 centavo entre tres; monto máximo; concepto recortado y de 100 caracteres.
- 26 rechazos con 422: concepto, monto (texto, `1000.0`, `1000.5`, `true`, fuera de rango, ausente), categoría, fecha (otros formatos, fecha imposible, con hora, número, `null`), identificadores no enteros, participantes vacíos, repetidos o mal formados, y campo desconocido.
- Rechazos con 400: fecha futura, quien pagó inexistente, participante inexistente y ambos incumplimientos a la vez, en cuyo caso gana `unknown_roommate`.
- Edición: parcial, sustitución de participantes con recálculo de partes, edición vacía, 404, y las prioridades 422 antes que 404 y 404 antes que 400.
- Listado: orden, cada filtro, los cuatro combinados, extremos del rango inclusivos, lista vacía para un roomie inexistente, 422 para filtros inválidos y 400 para un rango invertido.
- Pendiente del Paso 7, ahora por la API: con un gasto creado por la API, eliminar a quien lo pagó y a su participante da 409; tras eliminar el gasto, ambos se eliminan con 204.
- Ninguna petición rechazada guardó datos, todos los importes de las respuestas son enteros y el registro del servidor no contiene ningún error 500.

Reloj inyectable: con una aplicación creada con el reloj fijo en 2026-01-15, un gasto sin fecha se guarda con esa fecha y un gasto del 2026-01-16 se rechaza con `future_date`, aunque para el sistema esa fecha ya pasó.

En ambas verificaciones el servidor se detuvo al terminar y el puerto 8000 quedó libre.

### Decisiones

Del responsable del producto:

- Los dos gastos del oráculo se registran sin enviar `date` y toman la fecha de hoy mediante el reloj.
- El caso 10 se ejecuta en la base real; se acepta que el identificador 3 de gastos quede consumido.
- `"date": null` se rechaza con 422, en el alta y en la edición.
- Si coinciden varios incumplimientos de regla de negocio, primero `unknown_roommate` y después `future_date`.
- Cambios en el PRD: ese orden se añade a la sección 5.2, y el código `http_error` se añade a la tabla 5.4 con el significado «otro error HTTP generado por el servidor». Con esto queda cerrada la decisión pendiente del Paso 7.
- Las fechas solo se aceptan en formato `AAAA-MM-DD`, y los montos e identificadores del cuerpo son enteros estrictos.
- Las comprobaciones adicionales incluyen el caso pendiente del Paso 7 sin insertar filas a mano.

Del asistente, en puntos no listados:

- El servicio recibe el reloj como argumento y devuelve objetos propios (`ExpenseDetails`) con las partes ya calculadas; no devuelve los modelos de la base.
- En la edición solo se validan los campos enviados: una fecha guardada no se vuelve a comparar con hoy si la petición no la cambia.
- El concepto se recorta por los extremos y se guarda en forma Unicode normalizada; los espacios interiores no se tocan.
- Un monto inválido, sea cual sea el motivo, produce un único mensaje: «Debe ser un entero entre 1 y 99999999.».
- Los filtros llegan como texto en la dirección, así que sus identificadores se convierten a entero; la regla de enteros estrictos se aplica al cuerpo.
- En `unknown_roommate`, `details` indica el campo afectado (`paid_by_id`, `participant_ids` o ambos) y los identificadores que no existen.
- En `future_date`, `details` señala el campo `date`; en `invalid_date_range`, el campo `date_from`.
- Si un roomie se elimina entre la validación y el guardado, la restricción de la base lo impide y se responde con `unknown_roommate`.
- En la tabla 5.4 del PRD, la columna de estado de `http_error` dice «otro», porque ese código acompaña al estado que haya generado el servidor.
- Las comprobaciones adicionales se ejecutaron antes que el oráculo, para no tocar la base real con código sin probar; en el informe se presentan después.

### Problemas resueltos

Ninguno en este paso: no falló ninguna ejecución.

## Paso 9 — Pagos, saldos y resumen (2026-12-06)

### Petición resumida

Implementar los servicios y endpoints de pagos (registrar, listar y eliminar, sin edición), saldos con pagos sugeridos y resumen, con lo que la API queda completa en sus 14 endpoints. Saldos y pagos sugeridos salen del módulo de cálculos; los servicios no recalculan. Verificar con peticiones reales los casos 3 a 10 del contrato, que actúan como oráculo, y dejar la base real como al empezar.

### Lo que se hizo

- Antes de programar se repasó el oráculo contra las reglas del PRD para detectar contradicciones; no se encontró ninguna.
- Se entregó el plan y dos preguntas, y se esperó la respuesta.
- Se añadió a `app/calculations.py` la función pura `summarize_expenses`, con las clases `CategoryAmount` y `SummaryTotals`.
- Se ampliaron `app/errors.py` (dos excepciones) y `app/schemas.py` (esquemas de pagos, saldos y resumen).
- Se crearon los servicios `app/services/payments.py`, `app/services/balances.py` y `app/services/summary.py`.
- Se crearon las rutas `app/api/payments.py`, `app/api/balances.py` y `app/api/summary.py`, y se registraron en `app/api/__init__.py`.
- La comprobación de existencia de roomies se movió a `app/services/roommates.py` (`find_existing_ids`), para que gastos y pagos compartan una sola.
- Se completó la frase de prioridad de la sección 5.2 del PRD, con autorización expresa.
- Se comprobó que la API expone exactamente los 14 endpoints de la sección 5.5 del PRD.

Resultados contra el oráculo del responsable del producto, sobre la base real y en el orden indicado, 8 de 8:

| Caso | Esperado | Obtenido | Veredicto |
| --- | --- | --- | --- |
| 3. Saldos iniciales | Ana +66666, Luis −3333 y Sofía −63333; suma cero | Ana +66666, Luis −3333 y Sofía −63333; suma 0 | COINCIDE |
| 4. Pagos sugeridos | Sofía → Ana 63333 y Luis → Ana 3333 | Sofía → Ana 63333 y Luis → Ana 3333 | COINCIDE |
| 5. Resumen | Total 160000; servicios 100000, despensa 60000 y las otras tres en 0 | Total 160000; renta 0, servicios 100000, despensa 60000, limpieza 0, otros 0 | COINCIDE |
| 6. Pago Sofía → Ana 63333 | Ana +3333, Luis −3333 y Sofía 0 | 201; Ana +3333, Luis −3333 y Sofía 0 | COINCIDE |
| 7. Pago Luis → Ana 3333 | Todos en 0 y ningún pago sugerido | 201; todos en 0; pagos sugeridos vacíos | COINCIDE |
| 8. Pago de Ana a Ana | 400 | 400 `same_roommate_payment` | COINCIDE |
| 9. Eliminar a Ana | 409 | 409 `roommate_has_movements` | COINCIDE |
| 10. Estado final | Solo los dos gastos y saldos pendientes | Los dos pagos eliminados con 204; ningún pago; gastos 1 y 2; saldos iguales a los del caso 3 | COINCIDE |

Contenido final de la base real, igual que al empezar el paso: Ana (1), Luis (2) y Sofía (3); gastos «Recibo de luz» (1) y «Despensa» (2); ningún pago. Solo cambió el contador interno de identificadores de pagos, que queda en 2.

Comprobaciones del asistente, sobre una base temporal borrada al terminar, 45 de 45. No forman parte del oráculo:

- Sin datos: saldos y pagos sugeridos vacíos, resumen en cero con las cinco categorías y lista de pagos vacía.
- Pago que supera la deuda: sin ninguna deuda previa, un pago de 5000 deja a quien paga en +5000 y a quien recibe en −5000; con una deuda de 33333, un pago de 50000 se acepta y deja +16667 y −16667. En todos los casos los saldos suman cero y el pago sugerido resultante va en sentido contrario.
- Ejemplo CA-10.5 del PRD en sus dos partes.
- Roomie que solo tiene pagos: eliminar a quien solo hizo un pago y a quien solo lo recibió da 409 `roommate_has_movements`; tras eliminar el pago, ambos se eliminan con 204.
- Listado de pagos por fecha descendente y, a igual fecha, identificador descendente; los identificadores no se reutilizan.
- Resumen con gastos y pagos mezclados: los pagos no cuentan y el total es la suma de las categorías.
- Los saldos muestran el nombre nuevo tras renombrar a un roomie.
- Diez rechazos con 422 y seis con 400, incluido el orden: de 999 a 999 con fecha de mañana gana `unknown_roommate`; de Ana a Ana con fecha de mañana gana `same_roommate_payment`.
- Sin edición de pagos: `PATCH` y `PUT` sobre un pago dan 405 `method_not_allowed`.
- Ninguna petición rechazada guardó datos y el registro del servidor no contiene ningún error 500.

Además se comprobó que `summarize_expenses` reproduce las cifras del oráculo y rechaza categorías desconocidas o repetidas e importes no enteros, que `app/calculations.py` sigue sin importar nada del proyecto y que los tres servicios nuevos no contienen operaciones aritméticas ni llamadas a `sum()`. El análisis automático señaló una operación en `app/services/payments.py`; se revisó y es la anotación de tipo `datetime.date | None`, no un cálculo.

En ambas verificaciones el servidor se detuvo al terminar y el puerto 8000 quedó libre.

### Decisiones

Del responsable del producto:

- Orden entre errores 400: `unknown_roommate`, después `same_roommate_payment` y al final `future_date`. Cambio en el PRD: se completa con ese orden la frase de la sección 5.2.
- Se acepta que los identificadores 1 y 2 de pagos queden consumidos en la base real; el próximo pago será el 3.
- La fila de `http_error` en la tabla 5.4 del PRD conserva «otro» en la columna de estado.
- Un pago puede superar la deuda existente: no se rechaza ni se limita.
- Las comprobaciones adicionales incluyen el roomie que solo tiene pagos.
- Al cerrar, la base real queda exactamente como al empezar el paso.

Del asistente, en puntos no listados:

- Los totales del resumen se calculan en el módulo de cálculos y no con una suma en la base de datos, para que toda la aritmética esté en un solo lugar.
- Un servicio por recurso: pagos, saldos y resumen en módulos separados.
- El servicio de saldos solo reúne los datos, llama a `compute_balances` y a `suggest_payments` y añade los nombres.
- En `same_roommate_payment`, `details` señala el campo `to_roommate_id`; en `unknown_roommate`, el campo o los campos cuyo roomie no existe.
- El listado de pagos no tiene filtros, como fija el PRD.
- Los casos 3 y 4 del oráculo se comprueban sobre la misma respuesta, porque saldos y pagos sugeridos llegan juntos en `GET /balances`.
- En el caso 10 se exige que los saldos finales sean idénticos a los del caso 3, como prueba de que la base volvió al estado inicial.
- Las comprobaciones adicionales se ejecutaron antes que el oráculo, para no tocar la base real con código sin probar.

### Problemas resueltos

Ninguno en este paso: no falló ninguna ejecución.


## Paso 10 — Auditoría del backend contra el PRD (2026-12-06)

### Petición resumida

Auditar el backend contra el PRD, no contra lo que el código hace hoy: revisar cada requisito que afecte al backend, comprobar que ningún servicio importa FastAPI, que no hay TODO ni depuración, que el dinero no usa coma flotante y, con peticiones reales, que ningún caso límite de entrada produce un 500 y que todo error usa el formato único. Sin modificar nada hasta la aprobación de las correcciones.

### Lo que se hizo

- **Fase de auditoría, sin tocar ningún archivo.** Comprobaciones estáticas de solo lectura sobre 25 archivos (importaciones por capa, marcadores, funciones vacías, coma flotante, importaciones sin usar y textos de la documentación) y dos pasadas de peticiones reales contra bases temporales: una batería de 403 peticiones y una segunda pasada dirigida.
- **Resultado de la auditoría.** 46 de 403 peticiones con anomalía, entre ellas 30 respuestas 500. Se entregó la tabla «requisito → estado → archivo», nueve defectos (D1 a D9) y nueve correcciones propuestas con opciones.
- **Fase de corrección, tras la aprobación.** Se corrigieron D1 a D7; D8 se resolvió ajustando el PRD y D9 se dejó como está, por decisión del responsable del producto.
- **Verificación final.** La batería repetida dio 0 respuestas 500 y 0 anomalías en las 403 peticiones; la regresión de los oráculos de los pasos 7, 8 y 9 sobre una base temporal vacía coincidió en 22 de 22 casos. La base real no se tocó en ningún momento.

Comprobaciones del encargo:

| Comprobación | Antes | Después |
| --- | --- | --- |
| Ningún servicio importa FastAPI | Cumple | Cumple |
| Sin TODO, funciones vacías ni depuración | Cumple | Cumple |
| Dinero sin coma flotante | Cumple | Cumple |
| Casos límite sin ningún 500 | No cumple: 30 respuestas 500 | Cumple: 0 respuestas 500 |
| Todo error con el formato único | Cumple | Cumple |

### Defectos

**D1. Un identificador mayor que 9223372036854775807 producía un 500.**

- Causa: la base de datos guarda los identificadores en 64 bits y Python no puede entregarle un número mayor (`OverflowError: Python int too large to convert to SQLite INTEGER`). El error no se controlaba en la ruta, en el cuerpo ni en los filtros. Fueron 26 de las 30 respuestas 500.
- Petición que lo reproduce: `DELETE /api/v1/roommates/9223372036854775808`. Antes: 500 `internal_error`.
- Corrección: nuevo módulo `app/services/identifiers.py`, único punto donde se decide que un identificador fuera de rango es inexistente. Lo usan todos los servicios.
- Resultado al repetirla: 404 `roommate_not_found`. En el cuerpo, 400 `unknown_roommate`; en un filtro, 200 con lista vacía.

**D2. Un gasto con decenas de miles de participantes producía un 500.**

- Causa: la consulta de existencia de roomies superaba el límite de valores de SQLite (`too many SQL variables`).
- Petición que lo reproduce: `POST /api/v1/expenses` con `"participant_ids": [1, 2, …, 40000]`. Antes: 500.
- Corrección: la existencia y la carga de roomies se consultan por lotes de 500. No se añadió ningún máximo de participantes.
- Resultado al repetirla: 400 `unknown_roommate`.

**D3. Un carácter Unicode suelto en un texto producía un 500.**

- Causa: una media pareja de símbolo es JSON válido, pero no se puede guardar (`UnicodeEncodeError: surrogates not allowed`).
- Petición que lo reproduce: `POST /api/v1/roommates` con `{"name": "a\ud800b"}`. Antes: 500.
- Corrección: nombre y concepto pasan por `clean_text` en `app/schemas.py`, que lo rechaza.
- Resultado al repetirla: 422 `validation_error`, «Contiene un carácter Unicode no válido.».

**D4. Los cuerpos ilegibles respondían 400 `http_error` en lugar de 422.**

- Causa: cuando el framework no logra leer el cuerpo (bytes que no son UTF-8, anidamiento extremo, número desmesurado) genera él mismo un 400, que caía en el código de reserva.
- Petición que lo reproduce: `POST /api/v1/roommates` con los bytes `ff fe 00`. Antes: 400 `http_error`.
- Corrección: el manejador de errores HTTP convierte ese 400 en 422 `validation_error` con el campo `body`.
- Resultado al repetirla: 422, «El cuerpo de la petición no es un JSON válido.», igual que un JSON truncado.

**D5. La ruta y los filtros aceptaban identificadores que no están escritos como un entero.**

- Causa: la conversión de texto a entero del framework admite guiones bajos, signo más y espacios.
- Petición que lo reproduce: `PATCH /api/v1/roommates/1_0` con `{"name": "Renombrado"}`. Antes: 200, y renombró al roomie 10.
- Corrección: nuevo tipo `IdText`, que solo admite dígitos con signo menos opcional y ceros a la izquierda. Lo usan las cinco rutas con identificador y los dos filtros.
- Resultado al repetirla: 422 «Debe ser un número entero.». `PATCH /api/v1/roommates/002` sigue respondiendo 200.

**D6. Se aceptaban nombres invisibles y caracteres de control.**

- Causa: la validación solo consideraba vacío un texto sin caracteres o formado por espacios, y no revisaba los caracteres de control.
- Petición que lo reproduce: `POST /api/v1/roommates` con `{"name": "​"}`. Antes: 201, un roomie sin nombre visible.
- Corrección: regla nueva del responsable del producto, aplicada en `clean_text` y `has_visible_characters`, y añadida al PRD.
- Resultado al repetirla: 422 «El nombre no puede estar vacío.». Con `"a\u0000b"`: 422 «No puede contener caracteres de control.».

**D7. `/docs` mostraba textos en inglés.**

- Causa: el framework pone por defecto «Successful Response» y genera títulos como «Response List Roommates Api V1 Roommates Get» para las respuestas sin modelo con nombre.
- Petición que lo reproduce: `GET /openapi.json`. Antes: 14 apariciones de «Successful Response» y 4 títulos generados.
- Corrección: descripción en español de la respuesta correcta en las 14 operaciones y modelos con nombre para las listas y el estado.
- Resultado al repetirla: 0 apariciones y 0 títulos generados.

**D8. `name_key` puede superar los 40 caracteres declarados.**

- Causa: la clave de unicidad usa la conversión a minúsculas más completa de Python, en la que «ß» equivale a «ss» (decisión del asistente en el Paso 7).
- Petición que lo reproduce: `POST /api/v1/roommates` con 40 veces «ß». Resultado: 201; `name` mide 40 y `name_key`, 80.
- No se corrige el código, por decisión del responsable del producto. Se ajustó la sección 4.2 del PRD: `name_key` sin longitud fija, con la nota de la equivalencia.
- Resultado al repetirla: el mismo, ahora conforme con el PRD.

**D9. La cabecera `Allow` de un 405 está incompleta.**

- Causa: el framework rellena la cabecera con los métodos de una sola de las rutas que comparten dirección.
- Petición que lo reproduce: `PUT /api/v1/roommates`. Resultado: 405 con `Allow: GET`, aunque la ruta admite `GET` y `POST`.
- No se corrige, por decisión del responsable del producto: el PRD no exige esa cabecera.
- Resultado al repetirla: el mismo.

Pendientes que la auditoría confirmó y que no son defectos de esta fase: `python run.py --demo` (CA-18.3 y CA-18.4) y la interfaz (`/` y `/static/`).

### Decisiones

Del responsable del producto:

- D1: un identificador fuera del rango de la base se trata como inexistente, en un único punto de los servicios.
- D2: consulta por lotes, sin máximo de participantes.
- D3: 422 con mensaje en español.
- D4: 422 `validation_error` con el campo `body`.
- D5: solo dígitos, con signo menos opcional; se aceptan ceros a la izquierda.
- D6, como regla de negocio: nombre y concepto rechazan con 422 los caracteres de control, y un texto sin ningún carácter visible se trata como vacío.
- D7: textos en español en las 14 operaciones.
- D8: el código no cambia; se ajusta el PRD. D9: no se corrige.
- Cambios en el PRD: criterios nuevos CA-01.7 y CA-05.12, referencias añadidas en CA-03.1 y CA-08.3, y fila de `name_key` en la sección 4.2.

Del asistente, en puntos no listados:

- En el nombre, tabuladores y saltos de línea siguen contando como espacios, como en el Paso 7, y por tanto no se rechazan; en el concepto se recortan en los extremos y, si quedan en el interior, se rechazan como caracteres de control.
- Se consideran invisibles los separadores, los caracteres de control y los de formato. Los de formato se admiten dentro de un texto que tenga algo visible, porque forman parte de emojis compuestos y de textos en algunos idiomas.
- Un identificador de ruta o de filtro con más de 19 cifras se sustituye por un valor fuera de rango sin convertirlo, para no depender del límite de cifras de Python; los servicios lo tratan como inexistente.
- El mensaje de `unknown_roommate` enumera como máximo 10 identificadores inexistentes y resume el resto («y 39987 más»), para que la respuesta no crezca sin límite.
- Las listas y el estado del servicio usan modelos con nombre (`RoommateList`, `ExpenseList`, `PaymentList` y `HealthRead`); el contenido de las respuestas no cambia.
- En el esquema de `/docs` quedan títulos como «Amount Cents» o «RoommateRead»: el framework los deriva de los nombres de campos y clases, que por la regla 7 van en inglés. No se tocaron y se señalan al responsable del producto.
- La batería de auditoría y la regresión de oráculos se guardaron como scripts en la carpeta temporal de la sesión, fuera del proyecto, porque en esta actividad no se crean archivos de prueba.

### Problemas resueltos

- Los siete defectos corregidos, D1 a D7, descritos arriba.
- **Salida desmesurada en la verificación.** El script de comprobación imprimió entero un identificador de 5000 cifras. No afecta a la aplicación; es un descuido del script del asistente.
- **Mensaje de error sin límite.** Al repetir D2 se vio que el 400 enumeraba los casi 40000 identificadores inexistentes. Se acotó a 10 y se volvió a comprobar.


## Paso 11 — Diseño de la página y maqueta estática (2026-12-06)

### Petición resumida

Proponer dos o tres distribuciones de la página y dos o tres paletas, y, con la elección del responsable del producto, construir la maqueta estática (`index.html` y `styles.css`) con las cinco secciones del PRD y datos de ejemplo, todavía sin lógica, servida en `/`. Con accesibilidad básica, adaptable a pantallas estrechas y completa sin JavaScript. Sin frameworks de CSS, preprocesadores, tipografías externas ni CDN, y sin escribir `app.js`.

El responsable del producto respondió además a las dos consultas del Paso 10: en el concepto, los tabuladores y saltos de línea interiores se siguen rechazando con 422 (CA-05.12), y los títulos de campos y clases de `/docs` se quedan en inglés, por ser identificadores (regla 7).

### Lo que se hizo

- Se presentaron tres distribuciones y tres paletas, con una recomendación de cada una, más cuatro preguntas, y se esperó la elección.
- Se creó `app/static/index.html` con las cinco secciones (Saldos, Resumen, Roomies, Gastos y Pagos), datos de ejemplo y los estados pedidos a la vista.
- Se creó `app/static/styles.css` con la paleta elegida, tipografías del sistema y la distribución en dos columnas.
- Se creó `app/static/favicon.svg`.
- Se cambió `app/main.py`: `register_interface` sirve la página en `/` y sus archivos en `/static/`. La ruta `/` no figura en `/docs`, que sigue mostrando las 14 operaciones.
- Se cambió `run.py`: el navegador abre `/` en lugar de `/docs`.
- Se eliminó `app/static/.gitkeep`, con autorización expresa. No se borró ningún otro archivo.
- No se escribió `app.js` ni se modificó el PRD.

Verificación:

- Rutas: `/`, `/static/styles.css`, `/docs`, `/openapi.json` y la API responden 200; un archivo estático inexistente responde 404 con el formato único.
- Estructura de la página: un `h1`, cinco `h2`, las cinco secciones, los tres textos de saldo, 19 campos todos con etiqueta asociada, 21 botones todos con su tipo, 5 formularios, 91 `data-testid` sin repetidos, ningún identificador repetido, ningún recurso de otro origen y ningún `script` ni estilo en línea.
- Contraste, calculado a partir del propio `styles.css`: 22 combinaciones de texto, todas por encima de 4.5 a 1 (la menor, 5.92 a 1), y 7 de bordes y foco, todas por encima de 3 a 1 (la menor, 3.79 a 1).
- En un navegador real, a 1280 px: las dos columnas quedan lado a lado (384 y 808 px), sin desplazamiento horizontal.
- En un navegador real, a 360 px: las columnas se apilan, ningún elemento se sale de la pantalla y ningún control mide menos de 32 px de alto.
- Sin JavaScript: la página no carga ningún script. Tras pulsar los 21 botones, enviar los 5 formularios y pulsar Intro en el campo de nombre, la página no se recargó y el texto escrito seguía en el campo.
- El navegador solo pidió `/`, `/static/styles.css` y `/static/favicon.svg`, todo al propio servidor.
- `python run.py --check` terminó con «Comprobación superada». El servidor quedó detenido y la base real no cambió: Ana, Luis y Sofía, los gastos 1 y 2 y ningún pago.

Contraste de las combinaciones principales:

| Combinación | Uso | Contraste |
| --- | --- | --- |
| `#16202a` sobre `#ffffff` | Texto general sobre las tarjetas | 16.48 a 1 |
| `#16202a` sobre `#f2f4f6` | Texto general sobre el fondo de la página | 14.95 a 1 |
| `#4a5865` sobre `#ffffff` | Texto secundario | 7.30 a 1 |
| `#4a5865` sobre `#f6f8f9` | Ayudas de campo y lista vacía | 6.86 a 1 |
| `#0b6b6b` sobre `#ffffff` | Título, enlaces y botón discreto | 6.31 a 1 |
| `#0b6b6b` sobre `#f6f8f9` | Botón discreto dentro de un formulario | 5.92 a 1 |
| `#ffffff` sobre `#0b6b6b` | Botón principal | 6.31 a 1 |
| `#17663a` sobre `#e3f2e9` | «le deben» y aviso de éxito | 6.05 a 1 |
| `#a12d26` sobre `#fbe9e7` | «debe» | 6.14 a 1 |
| `#16202a` sobre `#e9edf0` | «al corriente» y etiqueta de categoría | 14.00 a 1 |
| `#a12d26` sobre `#ffffff` | Mensaje de error de un campo | 7.19 a 1 |
| `#7f201b` sobre `#fbe9e7` | Confirmación de borrado y aviso de error | 8.43 a 1 |
| `#ffffff` sobre `#a12d26` | Botón «Sí, eliminar» | 7.19 a 1 |
| `#523c05` sobre `#fff2cc` | Nota de datos de ejemplo | 9.38 a 1 |
| `#73808c` sobre `#ffffff` | Borde de campos y botones secundarios | 4.04 a 1 |
| `#16202a` sobre `#ffffff` | Aro de foco | 16.48 a 1 |

### Decisiones

Del responsable del producto:

- Distribución en dos columnas: «estado del hogar» a la izquierda y «movimientos» a la derecha, apiladas en pantallas estrechas.
- Paleta «Tinta y verde azulado», mostrando en el cierre el contraste calculado.
- Solo el tema claro, sin variante oscura.
- Datos de ejemplo: los de la base real más un pago de Luis a Ana por $33.33, para que se vean los tres textos de saldo. La maqueta lleva una nota visible de «datos de ejemplo» y ese pago no se registra en la base real.
- Quedan a la vista, para aprobar su aspecto: un campo con mensaje de error, una fila con la confirmación de borrado, un aviso de éxito, uno de error y una sección vacía.
- Se autoriza eliminar `app/static/.gitkeep` y ningún otro archivo.
- Al terminar, el servidor queda detenido y la base real intacta; la maqueta la abre el responsable del producto con `python run.py`.

Del asistente, en puntos no listados:

- Orden de las secciones en el documento: Saldos, Resumen y Roomies en la primera columna; Gastos y Pagos en la segunda. Es también el orden en que se apilan en pantallas estrechas.
- Las columnas se apilan por debajo de 56rem de ancho.
- Navegación con enlaces a las cinco secciones y un enlace «Saltar al contenido» para quien usa teclado.
- Los formularios usan `method="dialog"`, que fuera de un cuadro de diálogo no envía ni recarga nada: así cumplen el caso límite sin JavaScript y conservan su botón de envío para cuando llegue la lógica.
- Gastos y pagos se muestran como listas de fichas y no como tablas, porque una tabla de siete columnas no cabe en 360 px. El resumen por categoría sí es una tabla.
- Los montos usan una tipografía de ancho fijo del sistema, para que las cifras se alineen.
- El aro de foco es oscuro y separado del elemento, de modo que se distingue sobre cualquier fondo, incluido el botón verde azulado.
- Los botones de fila llevan un texto oculto con el nombre del registro («Eliminar a Ana»), para que un lector de pantalla los distinga.
- Además de los estados pedidos, se dejó a la vista el cambio de nombre de un roomie con error.
- Los avisos están diseñados para flotar en la esquina inferior derecha; en la maqueta se muestran dentro de la página, porque sin lógica taparían el contenido de forma permanente.
- Cada ejemplo de estado va en un recuadro punteado con su rótulo, para que no se confunda con el contenido normal.
- Los colores se definen una sola vez, como variables al inicio de `styles.css`; no hay ningún color escrito fuera de ellas.
- Se añadió `favicon.svg`, un archivo que la sección 6.3 del PRD no lista, porque sin icono el navegador registraba un error 404 en su consola.
- La página se sirve desde `app/main.py` y no desde la capa de API, porque no forma parte de la API.

### Problemas resueltos

- **Error 404 en la consola del navegador.** Al cargar la página, el navegador pedía `/favicon.ico`, que no existe. Se añadió `app/static/favicon.svg` y su referencia en la página; al recargar, la consola quedó sin errores.
- **Cabecera «Total» con tipografía de ancho fijo.** La cabecera de la columna de importes del resumen heredaba la tipografía de las cifras. Se corrigió en `styles.css`.
- **La herramienta de navegador escribe dentro del proyecto.** Las capturas y los registros de Playwright se guardan en `.playwright-mcp/`, en la carpeta del proyecto, y la herramienta rechazó la ruta temporal de la sesión. La carpeta no forma parte del proyecto ni está en `.gitignore`. No se borró, porque la autorización de borrado de este paso cubría un solo archivo; queda pendiente de la decisión del responsable del producto.
- **El primer intento de captura falló** por esa misma restricción de rutas (`File access denied … outside allowed roots`). Se repitió guardando la captura en la carpeta permitida.


## Paso 12 — `app.js`: Roomies y Gastos conectados con la API (2026-12-06)

### Petición resumida

Implementar `app.js` y conectar con la API las secciones de Roomies (alta, cambio de nombre y baja) y de Gastos (formulario en pesos que envía centavos, lista con filtros, edición y eliminación), con avisos para cada acción y cada error, sin recargas, sin diálogos nativos y sin insertar como HTML nada que escriba el usuario o devuelva la API. Sin conectar todavía saldos, pagos ni resumen, y sin alterar la base real.

Al aprobar la maqueta, el responsable del producto resolvió además las consultas del Paso 11; quedan anotadas abajo como decisiones suyas.

### Lo que se hizo

- Se entregó el plan y siete preguntas, y se esperó la respuesta.
- Se creó `app/static/app.js`: cliente de la API, conversión de dinero, avisos, errores junto a los campos y la lógica de Roomies y Gastos.
- Se cambió `app/static/index.html`: carga `app.js`; Roomies y Gastos se llenan desde la API y ya no tienen datos fijos ni ejemplos de estado; desaparece la nota general; Saldos, Resumen y Pagos conservan sus datos fijos con el rótulo «Datos de ejemplo: esta sección se conecta en el siguiente paso».
- Se cambió `app/static/styles.css`: rótulo de sección, aviso informativo, formulario en modo edición, botón deshabilitado mientras hay una petición en curso y la regla que oculta los elementos con el atributo `hidden`.
- Se borró la carpeta `.playwright-mcp/` y se añadió a `.gitignore`. La herramienta la volvió a crear durante la verificación y se borró de nuevo al terminar, también con autorización.
- Se añadió `favicon.svg` a la sección 6.3 del PRD.

Verificación:

- El servidor sirve `/`, `/static/app.js`, `/static/styles.css` y `/static/favicon.svg` con estado 200, y `app.js` supera la comprobación de sintaxis de Node.
- Comprobaciones estáticas de `app.js`: ningún uso de `innerHTML`, `outerHTML`, `insertAdjacentHTML` ni `document.write`; ninguno de `parseFloat`, `toFixed` ni `Number(`; ningún `alert`, `confirm` ni `prompt`; ninguna librería ni dirección externa; ningún `console.log`. Todos los identificadores que busca existen en la página.
- Recorrido en un navegador automatizado, contra una base temporal con los mismos datos que la real: 13 bloques, todos correctos, con 94 peticiones atendidas y ninguna respuesta 500.

Casos límite del encargo:

| Caso límite | Resultado |
| --- | --- |
| 1. Monto con formato inválido | Correcto. Once montos («12,5», «1.234,50», «abc», vacío, «0», «0.00», «250.505», «1000000», «1,23», «-5» y «.5») muestran su mensaje junto al campo y en un aviso, y ninguno envía una petición a la API. |
| 2. Nombre repetido (409) | Correcto. Aviso «Ya existe un roomie con ese nombre.», el mismo mensaje junto al campo, y la lista no cambia. |
| 3. Servidor sin respuesta | Correcto. Con el servidor detenido, el alta de roomie, el alta de gasto, los filtros y la eliminación muestran «No se pudo conectar con el servidor. Comprueba que CuentasClaras sigue en marcha y vuelve a intentarlo.»; los botones vuelven a quedar activos y lo escrito se conserva. |
| 4. Texto con etiquetas HTML | Correcto. «<b>Hola</b>» como nombre e «<i>Súper</i>» como concepto se ven tal cual en la lista, en los desplegables y en los avisos; no se crea ningún elemento `b` ni `i`. |

Otros resultados del recorrido:

- Conversión de pesos a centavos, comprobada contra lo enviado y lo guardado: «250» → 25000, «250.5» → 25050, «0.07» → 7, «$1,234.50» → 123450, «999,999.99» → 99999999, «0.1» → 10, «1.1» → 110, «4.35» → 435 y «1,234» → 123400.
- Errores de la API junto al campo y en un aviso: concepto en blanco, ningún participante y fecha de mañana.
- Edición: el formulario pasa a «Editar el gasto «Recibo de luz»» con el monto «1000.00»; guardar sin cambios muestra un aviso y no llama a la API; al cambiar solo el monto, el cuerpo enviado es exactamente `{"amount_cents":120000}` y las partes mostradas son las que devuelve la API.
- Confirmación de borrado dentro de la fila, con el foco inicial en «Cancelar»; ningún diálogo nativo.
- Escape cancela el cambio de nombre, la edición del gasto y la confirmación, y devuelve el foco al botón que abrió la acción. Se probó también con la tecla real.
- Filtros: categoría, quién pagó, tres filtros combinados sin resultado (con su mensaje de lista vacía), rango de fechas invertido (mensaje de la API junto a «Desde») y rango válido.
- Avisos: el de éxito desaparece entre los 3 y los 6 segundos; el de error permanece hasta pulsar «Cerrar». Flotan en la esquina inferior derecha.
- La página no se recargó, ningún control de Roomies o Gastos carece de `data-testid` y no hubo peticiones a otro origen.
- Los mensajes de la consola del navegador fueron solo los avisos del propio navegador por las respuestas 400, 409 y 422 que la prueba provocó; ningún error de JavaScript.

Los dos comandos de PowerShell para las pruebas manuales se validaron: la copia arranca con Ana, Luis y Sofía y los dos gastos, un alta de prueba cambió la copia y la base real no cambió.

Al terminar, el servidor quedó detenido y la base real intacta: Ana, Luis y Sofía, los gastos 1 y 2 y ningún pago.

### Decisiones

Del responsable del producto, al aprobar la maqueta:

- Se autoriza borrar la carpeta `.playwright-mcp/` completa y añadirla a `.gitignore`.
- Se autoriza añadir `app/static/favicon.svg` a la sección 6.3 del PRD.
- Los recuadros de «Ejemplo de estado» y la nota de «Datos de ejemplo» desaparecen de las secciones que se conectan en este paso.

Del responsable del producto, sobre este paso:

- Saldos, Resumen y Pagos conservan sus datos fijos con el rótulo «Datos de ejemplo: esta sección se conecta en el siguiente paso»; se quita la nota general.
- Monto: dígitos con punto decimal opcional y uno o dos decimales; se toleran «$», espacios y comas de miles bien colocadas; lo ambiguo se rechaza con un mensaje junto al campo; rango de 0.01 a 999,999.99.
- «Editar» carga el gasto en el formulario de arriba, con «Guardar cambios» y «Cancelar edición»; solo se envían los campos que cambiaron.
- Los avisos de éxito se cierran a los 5 segundos; los de error permanecen hasta pulsar «Cerrar».
- El navegador solo valida el formato del monto; todas las demás reglas las valida la API y la interfaz muestra su mensaje junto al campo y en un aviso.
- Se recorren los flujos y los cuatro casos límite en un navegador automatizado contra una base temporal; se autoriza borrar `.playwright-mcp/` también al final de este paso.
- Las pruebas manuales se ejecutan sobre una copia temporal de la base real, con dos comandos de PowerShell.
- El cambio de nombre se hace en la propia fila, con «Guardar nombre» y «Cancelar»; Escape cancela la edición del nombre, la del gasto y la confirmación de borrado.
- En la confirmación de borrado, el foco inicial queda en «Cancelar».
- Un mensaje de la API que suene técnico no se cambia: se propone su mejora como corrección al cerrar el paso.

Del asistente, en puntos no listados:

- `app.js` es un solo archivo sin librerías, cargado con `defer`.
- Si el servidor tarda más de 10 segundos, la petición se cancela y se trata como falta de conexión.
- El aviso de un error de la API muestra su `message` y, a continuación, los mensajes de `details` que añadan información.
- Hay un tercer tipo de aviso, informativo, para «No hay cambios que guardar» y «Se quitaron los filtros»; se cierra solo, como los de éxito.
- Mientras una petición está en curso, el botón que la lanzó queda deshabilitado, para evitar envíos dobles.
- Solo puede haber una acción abierta en una fila a la vez (un cambio de nombre o una confirmación).
- Tras cada acción, el foco va a un lugar previsible: al campo de nombre tras un alta o una baja, al botón «Cambiar nombre» tras renombrar y al título de la lista tras eliminar un gasto.
- Tras un cambio en los roomies se actualizan también los desplegables y las casillas del formulario y de los filtros, conservando lo que estaba elegido.
- Se quitaron de los campos los atributos `maxlength` y `max` que tenía la maqueta, para que esas reglas las valide solo la API, como decidió el responsable del producto. El plan decía que el formulario no dejaría elegir una fecha posterior a hoy; prevalece su decisión posterior.
- Una fecha vacía en el alta no se envía, de modo que la API usa hoy; el formulario propone hoy al cargar.
- Si no hay roomies, el formulario de gasto muestra «Agrega al menos un roomie para poder registrar gastos».
- Sin JavaScript, la página muestra un aviso de que lo necesita.
- La lista de gastos distingue «Todavía no hay gastos registrados» de «Ningún gasto cumple los filtros».

### Problemas resueltos

Ninguno: no falló ninguna ejecución ni ningún bloque del recorrido.

Límites de la verificación:

- El recorrido automatizado maneja la página con el mismo navegador que usaría una persona, pero rellena los campos y pulsa los botones por programa; solo la tecla Escape se probó además como pulsación real. Por eso se entregan pruebas manuales.
- Se probó en un navegador basado en Chromium; no se probó en Firefox.


## Paso 13 — Saldos, Pagos y Resumen conectados, y estados de la página (2026-12-06)

### Petición resumida

Conectar con la API las secciones de saldos (con pagos sugeridos que se registran con un clic), pagos y resumen, y diseñar los estados especiales de la página: sin roomies, sin gastos, cargando y sin conexión. Sin calcular ni guardar en el navegador saldos, pagos sugeridos ni totales, y sin alterar la base real.

Junto con el encargo, el responsable del producto aprobó el Paso 12 tras ejecutar sus pruebas manuales y solicitó tres correcciones sobre los mensajes propuestos.

### Incidencia del responsable del producto: pruebas manuales sobre la base real

- Qué pasó: las pruebas manuales del Paso 12 se ejecutaron por error sobre la base real y no sobre la copia. Quedaron de más el roomie «Dani» (identificador 4) y el gasto «Internet» (identificador 4).
- Qué se hizo, por indicación suya y antes de escribir nada: se leyó la base en modo de solo lectura para confirmar el contenido; se arrancó el servidor sobre la base real y, por la API, se eliminó primero el gasto 4 (`DELETE /api/v1/expenses/4`, 204) y después el roomie 4 (`DELETE /api/v1/roommates/4`, 204), comprobando antes que eran «Internet» y «Dani».
- Estado final: Ana (1), Luis (2) y Sofía (3); «Recibo de luz» (1) y «Despensa» (2); ningún pago; saldos +666.66, −33.33 y −633.33; total 1,600.00.
- Lo que no se recupera: los identificadores consumidos. El próximo roomie será el 7, el próximo gasto el 5 y el próximo pago el 3.
- Para que no se repita: `run.py` muestra ahora al arrancar la línea «Base de datos:» con la ruta en uso, y las pruebas manuales empiezan por comprobarla.

### Correcciones solicitadas por el responsable del producto

1. **«Debe ser un número entero.» no se cambia.** En su lugar, mientras no haya roomies, el botón «Guardar gasto» queda deshabilitado junto al texto «Agrega al menos un roomie para poder registrar gastos». Aplicada en `app.js` e `index.html`; comprobada en el navegador: sin roomies el botón está deshabilitado, el texto es visible e intentar enviar el formulario no hace ninguna petición.
2. **El mensaje «No puede contener caracteres de control.» pasa a «No puede contener saltos de línea, tabuladores ni otros caracteres de control.».** Aplicada en `app/schemas.py`; comprobada con cinco peticiones reales que devuelven 422 con el mensaje nuevo: nombre con `\u0007`, nombre con `\u0000`, concepto con tabulador, concepto con salto de línea y edición del concepto con salto de línea.
3. **«No existen estos roomies: 4.» se queda como está:** es preciso y el caso es excepcional. Sin cambios.

### Lo que se hizo

- Se entregó el plan y cinco preguntas, y se esperó la respuesta.
- Se restauró la base real (incidencia de arriba) antes de escribir nada.
- Se amplió `app/static/app.js`: saldos, pagos sugeridos, pagos y resumen; `refreshAll`, que vuelve a pedir las cinco secciones tras cada cambio; textos de espera; consulta periódica del estado del servidor y recuperación automática.
- Se cambió `app/static/index.html`: las tres secciones pierden los datos fijos, los rótulos de «Datos de ejemplo» y los ejemplos de estado; se añaden el aviso fijo de sin conexión, los textos de espera y los textos de requisito de los formularios.
- Se cambió `app/static/styles.css`: aviso de sin conexión, texto de espera y texto de requisito; se quitaron los estilos de la maqueta que ya no se usan.
- Se cambió `app/schemas.py` (corrección 2) y `run.py` (línea «Base de datos:»).
- No se modificó el PRD.

Resultados contra el oráculo del responsable del producto, en un navegador automatizado sobre una base temporal:

| Punto | Esperado | Obtenido | Veredicto |
| --- | --- | --- | --- |
| 7. Saldos y total con los datos actuales | A Ana le deben $666.66, Luis debe $33.33, Sofía debe $633.33; total $1,600.00 | «le deben $666.66», «debe $33.33», «debe $633.33»; total «$1,600.00» | COINCIDE |
| 8. Registrar el pago sugerido Sofía → Ana | Sofía queda «al corriente» sin recargar la página | Sofía «al corriente», Ana «le deben $33.33», Luis «debe $33.33»; la página no se recargó | COINCIDE |
| 9. Servidor detenido y arrancado de nuevo | Aparece el aviso de sin conexión; al arrancar, desaparece y los datos se recuperan | El aviso apareció solo 3 segundos después de detener el servidor y desapareció solo 2 segundos después de arrancarlo, con los datos recuperados | COINCIDE |

Resto del recorrido, todo coincidente:

- Pagos sugeridos «Sofía le paga a Ana $633.33» y «Luis le paga a Ana $33.33»; resumen con las cinco categorías; lista de pagos vacía con su mensaje.
- El pago sugerido se registra con un clic, sin confirmación, y envía exactamente `{"from_roommate_id":3,"to_roommate_id":1,"amount_cents":63333}`.
- Con los dos pagos sugeridos registrados, todos quedan «al corriente» y aparece «Las cuentas están saldadas: nadie debe nada.».
- Eliminación de pagos con confirmación en la fila, foco inicial en «Cancelar» y Escape para cancelar; los saldos vuelven a los iniciales.
- Formulario de pago: monto inválido (sin petición a la API), pago a uno mismo y fecha futura (mensaje de la API junto al campo y en un aviso), y pago de $100.00 de Luis, que solo debía $33.33: se acepta y Luis pasa a «le deben $66.67».
- Un gasto nuevo actualiza a la vez saldos, pagos sugeridos y resumen; al eliminarlo, todo vuelve.
- Renombrar un roomie actualiza saldos, pagos sugeridos y desplegables de pago.
- Sin gastos: «Todavía no hay gastos registrados.», todos «al corriente», total «$0.00» con las cinco categorías.
- Sin roomies: mensajes en Roomies y en Saldos; «Guardar gasto» y «Registrar pago» deshabilitados con su texto. Con un solo roomie, «Guardar gasto» se habilita y «Registrar pago» sigue deshabilitado.
- Sin conexión: los datos siguen a la vista y los botones activos; pulsar «Registrar este pago» o «Reintentar ahora» muestra el aviso emergente de falta de conexión; la consulta automática no genera avisos emergentes.
- Recuperación: se ve «Cargando…» un instante, vuelven los datos, aparece «Se recuperó la conexión y los datos están al día.» y la página no se recarga.
- Ningún control sin `data-testid`, ningún diálogo nativo, ninguna petición a otro origen, ninguna respuesta 500 en 205 peticiones.

Comprobaciones estáticas de `app.js`: ningún uso de `innerHTML` ni equivalentes; ninguno de `parseFloat`, `toFixed` ni `Number(`; ningún almacenamiento en el navegador; ninguna suma ni acumulación de importes; supera la comprobación de sintaxis de Node. El contraste de los estilos nuevos va de 6.86 a 15.47 a 1.

Al terminar, el servidor quedó detenido, la base temporal y la carpeta `.playwright-mcp/` borradas, y la base real igual que tras su restauración.

### Decisiones

Del responsable del producto:

- Restaurar la base real antes de escribir nada, eliminando por la API primero el gasto y después el roomie.
- Consulta del estado del servidor cada 5 segundos mientras la página está visible; aviso fijo con «Reintentar ahora»; al volver la conexión, el aviso se quita y se recargan todas las secciones.
- Sin conexión, los datos cargados siguen a la vista y los botones siguen activos.
- «Cargando» solo en la primera carga y al recuperar la conexión.
- Con menos de dos roomies, «Registrar pago» queda deshabilitado junto al texto «Agrega al menos dos roomies para poder registrar pagos».
- Autorización permanente para borrar `.playwright-mcp/` al final de este paso y de los siguientes en que se use el navegador. Solo esa carpeta.
- «Registrar este pago» no pide confirmación; un pago equivocado se elimina de la lista de pagos.
- Las pruebas manuales repiten los dos comandos de PowerShell y empiezan por comprobar que se trabaja sobre la copia.

Del asistente, en puntos no listados:

- `run.py` imprime al arrancar la línea «Base de datos:» con la ruta en uso. Es la forma de comprobar sobre qué base se trabaja, y responde a la incidencia.
- Tras cada cambio se vuelven a pedir a la API las cinco secciones a la vez, en lugar de decidir cuáles pudieron cambiar.
- El texto del saldo se elige en el navegador según el signo del valor que entrega la API; el importe se muestra sin signo, porque el signo lo expresa el texto.
- El formulario de pago propone por defecto al primer roomie como quien paga y al segundo como quien recibe, para no ofrecer de entrada un pago a uno mismo.
- La eliminación de un pago se confirma dentro de la fila, como las demás.
- La consulta automática del estado del servidor no muestra avisos emergentes cuando falla: basta el aviso fijo. Sí los muestran las acciones del usuario y «Reintentar ahora».
- Una acción que falla por falta de conexión activa el aviso fijo al instante, sin esperar a la siguiente consulta.
- Al recuperar la conexión se muestra un aviso de éxito.
- Nunca hay dos consultas del estado del servidor a la vez.
- El aviso de sin conexión se queda pegado arriba al desplazarse.
- Si la primera carga falla, cada sección muestra «Sin conexión: los datos aparecerán cuando el servidor vuelva a responder».
- El motivo por el que un formulario está deshabilitado se enlaza al botón, para que un lector de pantalla lo anuncie.

### Problemas resueltos

- **Código de prueba roto por las comillas de PowerShell.** La primera comprobación de la corrección 2 falló con `SyntaxError: unterminated string literal`, porque el código iba dentro de la línea de comandos. No intervino la aplicación. Se repitió pasando el código por la entrada estándar.
- **Error en un script de comprobación del navegador.** Un script buscó por `data-testid` un contenedor que solo tiene `id` (`TypeError: Cannot read properties of null`). La página no falló. Se corrigió el script y se repitió.
- **Aviso de recuperación no observado a la primera.** Cuando se consultó, el aviso de éxito ya había caducado a los 5 segundos. Se repitió un ciclo completo de parada y arranque registrando los avisos, y se confirmó.

Límites de la verificación:

- El recorrido rellena los campos y pulsa los botones por programa; por eso se entregan pruebas manuales.
- Se probó en un navegador basado en Chromium, no en Firefox.
- Cada consulta fallida del estado del servidor deja una línea de error en la consola del navegador. La escribe el propio navegador y no se puede evitar desde la página.
- El estado «sin conexión en la primera carga» no se pudo provocar: si el servidor está detenido, la página misma no se carga.


## Paso 14 — Auditoría de la interfaz contra el PRD y la accesibilidad (2026-12-06)

### Petición resumida

Auditar la interfaz contra el PRD y contra la accesibilidad básica (etiquetas, foco visible, teclado, contraste medido), comprobar el saneamiento de datos, que toda llamada fallida termina en un aviso o estado visible y que no hay TODO ni depuración, y revisar tres casos límite: foco tras eliminar, duración de los errores y página a 360 px. Sin modificar nada hasta la aprobación de las correcciones y sin proponer rediseño ni cambio de paleta.

### Fase de auditoría (sin tocar ningún archivo)

Método: comprobaciones estáticas de solo lectura sobre `app.js`, `index.html` y `styles.css`, y pruebas en un navegador real (Chromium) contra una base temporal: 738 peticiones, ninguna respuesta 500. La base real no cambió.

Comprobaciones del encargo:

| Comprobación | Resultado |
| --- | --- |
| Etiqueta en cada campo | Cumple: 15 campos fijos y los creados por código |
| Foco visible | Cumple: aro de 3 px en 12 tipos de control, contraste de 14.06 a 16.48 a 1 |
| Operación completa con teclado | No cumple, por D2 y D3; el resto funciona con teclas reales |
| Contraste medido | Cumple en 60 de 61 combinaciones medidas en la página; la excepción es D7 |
| Datos sin sanear en el HTML | Cumple: 0 usos de `innerHTML`; texto literal en 13 lugares probados |
| Toda llamada fallida termina en aviso o estado | Cumple en las 12 probadas, con el matiz de D6 |
| Sin TODO, funciones vacías ni depuración | Cumple |
| Foco tras eliminar | Cumple en gasto, pago y roomie; se pierde tras un pago sugerido (D3) |
| Duración de un error | Aviso de error: hasta «Cerrar»; aviso de éxito: 5 s; mensaje junto al campo: hasta reenviar |
| Página a 360 px | Cumple con datos normales (345 px); no cumple con textos largos (D1) ni con avisos apilados (D2) |

Criterios del PRD:

| Criterio | Estado |
| --- | --- |
| CA-16.1, CA-16.2, CA-16.4 a CA-16.11 | Cumplen |
| CA-16.3 Las secciones se actualizan solas | Cumple; dudoso si la actualización falla (D6) |
| CA-02.2, CA-07.9, CA-10.6, CA-11.6, CA-11.9, CA-18.7 | Cumplen |
| RNF-03, RNF-08, RNF-09 | Cumplen |
| RNF-10 Usable a 360 px, etiquetas y teclado | No cumple (D1, D2, D3) |
| RNF-12 Chromium y Firefox | Dudoso: solo se probó en Chromium |

### Defectos encontrados, con sus mediciones

- **D1 (alta). Desborde a 360 px con textos largos sin espacios.** Con un nombre de 40 caracteres y un concepto de 100, el documento mide: 647 px por el nombre en Saldos y en pagos sugeridos; 709 px en la confirmación de borrado de un pago; 1593 px en el título «Editar el gasto «…»»; 1594 px en la confirmación de borrado del gasto. No parten el texto `balance-name`, `suggestion-who`, `confirm-text` ni el título del formulario.
- **D2 (alta). Los avisos de error se acumulan, tapan el formulario y cuesta cerrarlos con teclado.** No hay límite. A 360 px, tres avisos ocupan 310 de 740 px (42 %) y cubren campos y botón del formulario de gasto; a 1280 px, cuatro ocupan el 37 %. Del campo de nombre al primer «Cerrar» hay 34 paradas de tabulador de 46. Escape no los cierra.
- **D3 (media). El foco se pierde tras «Registrar este pago»:** queda en ningún elemento.
- **D4 (media). Un cambio de nombre a medio escribir se pierde al actualizarse la página:** con «Texto a medias» escrito, registrar un pago devolvió el campo a «Sofía».
- **D5 (media). Dos Intro seguidos en «Agregar» envían dos peticiones:** un aviso de éxito y después un 409 espurio. Los formularios de roomie y de filtros no comprueban si hay una petición en curso.
- **D6 (media). Si la actualización falla después de guardar bien, la pantalla queda atrasada:** con `GET /summary` fallando tras un alta, el roomie quedó guardado, salieron un aviso de éxito y otro de error, y la lista no lo mostraba. Leído en el código y sin reproducir: en la primera carga, un error interno del servidor se presenta como «Sin conexión».
- **D7 (baja, dudoso). Botón deshabilitado a 3.05 a 1:** `#fcfdfd` sobre `#5d9c9d`. La pauta exime a los controles deshabilitados.
- **D8 (baja, dudoso). Anuncios para lectores de pantalla:** la zona de avisos no es una región viva. Sin verificar con un lector real.
- **D9 (baja). `aria-invalid` sobre el `fieldset`** de participantes, donde no está admitido.
- **D10 (baja). El aviso de sin conexión mide 167 px a 360 px,** el 23 % de la ventana.

Observaciones sin defecto: el mensaje junto a un campo permanece hasta reenviar; cinco clases de la página no tienen regla de estilo.

### Correcciones solicitadas por el responsable del producto tras la auditoría

0. Escribir esta entrada antes de tocar código.
1. **D1:** las palabras largas se parten; no se recorta ningún dato. Criterio de aceptación: con un nombre de 40 caracteres y un concepto de 100, el documento no supera 360 px en ninguno de los cuatro casos medidos.
2. **D2:** tres cambios juntos: máximo de tres avisos a la vez, Escape cierra los avisos cuando no hay otra cosa que cancelar, y un error repetido no se duplica. Los avisos de error siguen sin cerrarse solos.
3. **D3:** el foco va al título «Pagos sugeridos».
4. **D4:** lo escrito a medias se conserva al repintar la fila.
5. **D5:** se ignora el envío mientras el botón esté ocupado, en roomies, filtros y cambio de nombre.
6. **D6:** mensaje propio «Se guardó, pero no se pudo actualizar la página» y aviso fijo con «Reintentar ahora»; en la primera carga, distinguir «sin conexión» de «error del servidor». Ese segundo caso hay que reproducirlo antes de corregirlo; si no se reproduce, se dice y no se toca.
7. **D7:** estilo propio sin transparencia y con contraste suficiente; el botón deshabilitado debe seguir distinguiéndose a simple vista del habilitado.
8. **D8:** zona de avisos como región viva. Queda registrado como «sin verificar con un lector de pantalla real».
9. **D9:** quitar `aria-invalid` del `fieldset` y mantener el mensaje asociado.
10. **D10:** texto más corto en pantallas estrechas, con el botón en la misma línea.

Otras decisiones del responsable del producto:

- El mensaje junto al campo se queda como está.
- Firefox: una pasada manual corta, de no más de ocho comprobaciones, que ejecuta él. El RNF-12 no se modifica.
- Las cinco clases sin regla de estilo se quedan.
- Orden de trabajo: D1, D2, D3, D5, D4, D6 y después D7 a D10. Tras cada grupo se comprueba que la página carga sin errores de consola.
- Si una corrección cambia un criterio del PRD, se muestra el cambio exacto y se espera su aprobación.
- Todas las comprobaciones van contra una base temporal; la base real no se toca y el servidor no queda en ejecución.
- Al terminar: repetir las mediciones de la auditoría y los oráculos de los pasos 12 y 13, y entregar una tabla «antes y después» por defecto, con el total de peticiones y de respuestas 500.
- Si el contexto no alcanza: detenerse en un punto limpio, actualizar esta bitácora con lo hecho y lo pendiente, y avisar.

### Estado de las correcciones

Al escribir esta entrada no se ha tocado ningún archivo de código. Pendientes, en este orden: D1, D2, D3, D5, D4, D6, D7, D8, D9, D10; después, la verificación final y la actualización de `CLAUDE.md`.

Avance (se actualiza durante el trabajo): corregidos y comprobados en el navegador D1, D2, D3, D5, D4 y D6, en ese orden. Durante la corrección apareció un defecto nuevo, D11: el servidor no enviaba `Cache-Control` y el navegador podía usar una copia atrasada de `app.js`; corregido en `app/main.py` (`Cache-Control: no-cache` en la página y en `/static/`). También se corrigió que el foco se perdiera al fallar una acción, porque el botón se deshabilita mientras dura la petición. Pendientes: D7, D8, D9, D10, la verificación final con la tabla «antes y después», y `CLAUDE.md`.

### Resultado de las correcciones (cierre del Paso 14)

Todas las correcciones solicitadas quedaron aplicadas y comprobadas en un navegador real (Chromium) contra bases temporales, ya borradas. No se modificó el PRD: ninguna corrección cambia un criterio.

| Defecto | Antes | Después |
| --- | --- | --- |
| D1 Desborde a 360 px con un nombre de 40 caracteres y un concepto de 100 | 647, 709, 1593 y 1594 px en los cuatro casos | 345 px en los cuatro; texto completo, sin recortar |
| D2 Avisos de error | Sin límite; 3 avisos = 42 % de la ventana; Escape no los cerraba; un error repetido se duplicaba | Máximo 3 a la vez; el mismo error repetido deja 1 aviso (13 %); Escape los cierra; siguen sin cerrarse solos |
| D3 Foco tras «Registrar este pago» | En ningún elemento | En el título «Pagos sugeridos», con aro de foco |
| D4 Cambio de nombre a medio escribir | Se perdía al repintar la fila | Se conserva y se guarda tal cual; Escape lo descarta |
| D5 Dos Intro seguidos | 2 peticiones y un 409 espurio | 1 petición en roomies, filtros y cambio de nombre |
| D6 Actualización fallida tras guardar | Aviso de error y pantalla atrasada sin indicarlo | «Se guardó, pero no se pudo actualizar la página», aviso fijo «El servidor respondió con un error», reintento automático y recuperación |
| D6 Primera carga con error del servidor | Reproducido: decía «Sin conexión» y alternaba con «Cargando…» cada 5 s | Dice «El servidor respondió con un error» y no alterna |
| D7 Botón deshabilitado | 3.05 a 1, por transparencia | 6.2 a 1; gris con borde discontinuo, frente al verde azulado del habilitado |
| D8 Lectores de pantalla | Zona de avisos sin marcar | Región viva con nombre «Avisos»; sin verificar con un lector de pantalla real |
| D9 `aria-invalid` en el `fieldset` | Presente | Ausente; el mensaje sigue asociado y los campos sí lo llevan |
| D10 Aviso de sin conexión a 360 px | 167 px (23 %) | 67 px (9 %), solo el título y el botón en la misma línea |

Defectos nuevos encontrados durante la corrección:

- **D11. El navegador podía usar una copia atrasada de `app.js`.** Causa: el servidor no enviaba `Cache-Control` para la página ni para `/static/`. Se detectó porque la corrección de D2 no se aplicaba al recargar. Corrección, decisión del asistente: `app/main.py` responde con `Cache-Control: no-cache`, de modo que el navegador revalida cada archivo (304 si no cambió). Comprobado: las correcciones siguientes se cargaron sin renovar la caché a mano.
- **El foco se perdía cuando una acción fallaba,** porque el botón se deshabilita mientras dura la petición. Corregido junto con D3: el foco vuelve al botón.

Observación sin corregir, para decisión del responsable del producto: un pago sugerido puede superar el máximo que admite la API (99 999 999 centavos). Con un saldo de $1,249,333.33, «Registrar este pago» respondió 422 con «Debe ser un entero entre 1 y 99999999.». Solo ocurre con deudas superiores a $999,999.99.

Verificación final, sobre una base temporal limpia: 222 peticiones y ninguna respuesta 500.

- Oráculos de los pasos 12 y 13: 12 de 12 comprobaciones coinciden (saldos +666.66, −33.33 y −633.33; total 1,600.00; pago sugerido Sofía → Ana; los cuatro casos límite del Paso 12).
- Ciclo real de parada y arranque: aviso visible 4 segundos después de detener el servidor y oculto 3 segundos después de arrancarlo, con «Se recuperó la conexión y los datos están al día.».
- Contraste: 61 combinaciones medidas, ninguna por debajo del mínimo; la menor, 5.92 a 1. Aro de foco de 3 px en los 7 controles repasados.
- Comprobaciones estáticas de `app.js`: sin `innerHTML`, sin `parseFloat`, sin depuración y sin almacenamiento en el navegador; los 49 identificadores que busca existen.
- `python run.py --check`: «Comprobación superada».

Durante todo el trabajo de corrección hubo 689 peticiones y 59 respuestas 500; todas se provocaron a propósito al eliminar la tabla de pagos de la base temporal para reproducir D6.

La base real no cambió, el servidor quedó detenido y la carpeta `.playwright-mcp/` se borró.

Decisiones del asistente en puntos no listados:

- D1 se resuelve solo con estilos: las palabras largas se parten en los textos que puede escribir el usuario.
- D2: un aviso repetido sustituye al anterior en lugar de sumarse; al llegar un cuarto aviso se cierra el más antiguo; Escape cancela primero la acción abierta y, si no hay ninguna, cierra los avisos.
- D4: además del texto, se devuelve el foco al campo si estaba en él al repintarse la fila.
- D5: la comprobación está en un solo punto, la función que ejecuta la acción de cualquier botón.
- D6: hay un tipo de aviso nuevo, «Atención», con el aspecto de un error y que tampoco se cierra solo. Mientras el servidor sigue fallando, los datos anteriores siguen a la vista, sin «Cargando…» entre reintentos.
- D8: los avisos de éxito e informativos ya no llevan papel propio, para que no se anuncien dos veces; los de error conservan el suyo.
- D10: en pantallas de hasta 30rem el aviso fijo muestra solo su título.
- Tras cada grupo (D1; D2; D3 con D5; D4; D6; D7 a D10) se recargó la página y se comprobó que no había errores de JavaScript en la consola; los únicos mensajes fueron los del propio navegador por las respuestas de error provocadas.

Problemas resueltos durante el trabajo:

- La caché del navegador (D11), descrita arriba.
- Un script de comprobación devolvió por error todo el texto de la página; no afectó a la aplicación.
- La herramienta rechazó un comando por combinar `taskkill /PID` con un borrado en la misma línea; se separó en dos.

### Aprobación y verificación del responsable del producto (comunicadas el 2026-12-07)

- El responsable del producto aprobó el Paso 14.
- **Verificación suya del RNF-12 en Firefox.** La pasada corta la ejecutó él, no el asistente, con el motor Firefox 150 automatizado (Playwright) y sobre una copia temporal de la base. Resultado que comunicó: las ocho comprobaciones correctas, sin errores de consola ni diálogos nativos; con un nombre de 40 caracteres y un concepto de 100, el documento midió 360 px a 360 px de ancho. El RNF-12 no cambia.
- **Decisión sobre la observación pendiente.** El pago sugerido que supera el máximo de la API (deudas mayores de $999,999.99) no se corrige: se documenta en las limitaciones conocidas del `README.md`, junto con «región de avisos sin verificar con un lector de pantalla real».


## Paso 15 — Datos de demostración y `README.md` (2026-12-07)

El Paso 15 empieza en una sesión nueva, porque la anterior agotó su contexto. Antes de actuar, el asistente leyó completos `CLAUDE.md`, `docs/PRD_REQUISITOS.md` y esta bitácora.

### Petición resumida

Implementar la carga de datos de demostración (`python run.py --demo`: tres roomies, varios gastos y un pago, solo sobre una base vacía y pasando por las validaciones de los servicios) y redactar `README.md` para un evaluador que ejecutará la aplicación en su equipo sin ayuda. Sin dependencias nuevas, sin escribir directamente en la base, sin alterar los datos existentes y sin describir en el README funciones o pruebas que no existen.

### Lo que se hizo

- Se entregó el plan y seis preguntas, y se esperó la respuesta.
- Se creó `app/demo_data.py`: los datos de ejemplo, la validación previa con los esquemas de la API, la carga con los servicios de roomies, gastos y pagos, y un punto de entrada (`python -m app.demo_data`) que escribe el resultado en la consola.
- Se cambió `run.py`: opción `--demo`, combinable con `--check` y `--no-browser`, y descrita en la ayuda. Antes de arrancar el servidor ejecuta la carga con el Python de `.venv`.
- Se creó `README.md` con los nueve apartados del contrato y un apartado de qué se verificó y qué no.
- Se añadió la línea de `README.md` a la sección 6.3 del PRD, con autorización expresa. La de `app/demo_data.py` ya figuraba.

Verificación, toda sobre bases temporales fuera del proyecto, ya borradas, sin abrir el navegador:

- **Base vacía.** `python run.py --demo --check`: «Datos de demostración: cargados (3 roomies, 6 gastos y 1 pago).», «Comprobación superada» y código 0.
- **Dos veces seguidas.** La segunda ejecución sobre la misma base: «Aviso: la base de datos ya contiene datos (3 roomies, 6 gastos y 1 pago); no se cargan los datos de demostración y no se modifica nada.», «Comprobación superada» y código 0. Tras una tercera ejecución, la API seguía devolviendo 3 roomies, 6 gastos y 1 pago.
- **`--demo` con `--check`.** Termina solo; después de cada ejecución el puerto 8000 quedó libre.
- **Base con datos.** Sobre una copia temporal de la base real: aviso con «3 roomies, 2 gastos y 0 pagos» y SHA-256 del archivo idéntico antes y después (`D1778E2F…D17463D7`). Sobre la base real no se ejecutó `--demo`; su SHA-256 es el mismo al empezar y al terminar el paso.

Oráculo del responsable del producto, con peticiones reales a la API tras la carga, 10 de 10:

| Comprobación | Esperado | Obtenido | Veredicto |
| --- | --- | --- | --- |
| Roomies | Ana, Luis y Sofía | Ana, Luis y Sofía | COINCIDE |
| Gastos tras tres ejecuciones de `--demo` | 6 | 6 | COINCIDE |
| Pagos tras tres ejecuciones de `--demo` | 1 | 1 | COINCIDE |
| Saldos | Ana +517549, Luis −103500, Sofía −414049 | Ana +517549, Luis −103500, Sofía −414049 | COINCIDE |
| Suma de saldos | 0 | 0 | COINCIDE |
| Pagos sugeridos | Sofía → Ana 414049; Luis → Ana 103500 | Sofía → Ana 414049; Luis → Ana 103500 | COINCIDE |
| Total gastado | 1544350 | 1544350 | COINCIDE |
| Por categoría | renta 1200000, servicios 144900, despensa 123450, limpieza 31000, otros 45000 | renta 1200000, servicios 144900, despensa 123450, limpieza 31000, otros 45000 | COINCIDE |
| Fechas futuras (hoy 2026-12-07) | 0 | 0 | COINCIDE |
| Categorías con al menos un gasto | 5 | 5 | COINCIDE |

Comprobaciones del asistente, que no forman parte del oráculo:

- Con un gasto de ejemplo alterado en memoria (monto 0), la carga se detiene con código 1 y el mensaje «no se guardó nada»; la base quedó con 0 roomies, 0 gastos y 0 pagos. Con una fecha futura (días de antigüedad −1), lo mismo.
- `run.py` se analiza con la gramática de Python 3.6 y la ayuda muestra `--demo`.
- La lista de endpoints del README se tomó de `/openapi.json` con la aplicación en ejecución: 14 operaciones, con los mismos métodos, rutas y códigos que la sección 5.5 del PRD.
- `python run.py --check` final, sin `--demo`: «Comprobación superada».

No se comprobó: el fallo al guardar a medias (no se encontró forma de provocarlo sin escribir directamente en la base), ni nada en macOS o Linux.

### Decisiones

Del responsable del producto:

- Datos: Ana, Luis y Sofía; seis gastos (renta 1200000, luz 85000, internet 59900, súper 123450, limpieza 31000 y pizza 45000) y un pago de Luis a Ana de 200000, con fechas de 20, 12, 10, 6, 4, 1 y 3 días atrás. Aprobó el oráculo tras recalcularlo a mano.
- Base vacía significa sin ningún roomie, gasto ni pago.
- La entrega no incluirá el archivo de la base; lo retira él al empaquetar. El asistente no borra nada y la base actual se queda como está. El README explica que la base se crea vacía en el primer arranque, cómo empezar de cero y que borrar no se puede deshacer.
- La verificación con datos se hace solo sobre una copia temporal de la base real, comparando su SHA-256; sobre la base real no se ejecuta `--demo`.
- Si la carga falla, se muestra el error y el arranque se detiene con código 1, sin borrar nada. Todos los datos se validan con los esquemas antes de la primera escritura; si aun así falla al guardar, el mensaje indica cómo volver a una base vacía.
- Cambio en el PRD: solo la línea de `README.md` en la sección 6.3.
- Los 14 endpoints del README salen de `/openapi.json`. El README da los comandos para Windows, macOS y Linux y dice qué se verificó y qué no.
- Ninguna comprobación abre el navegador ni deja el servidor en ejecución.

Del asistente, en puntos no listados:

- El PRD no tiene un apartado de historial de cambios: su encabezado remite a esta bitácora. El cambio de la sección 6.3 se anota aquí y no se creó un apartado nuevo en el PRD, porque la autorización cubría solo esa línea. Queda señalado al responsable del producto.
- `run.py` no carga los datos él mismo, porque solo usa la biblioteca estándar: ejecuta `python -m app.demo_data` con el Python de `.venv`, antes de arrancar el servidor y después de comprobar el puerto.
- Que la base ya tenga datos no es un error: aviso, código 0 y el arranque continúa.
- El aviso y el mensaje de carga indican cuántos roomies, gastos y pagos hay.
- En los datos de ejemplo, quien paga y los participantes se citan por nombre; los identificadores se resuelven al cargar. La validación previa usa identificadores provisionales (la posición de cada roomie) y se repite con los reales tras crear los roomies.
- Además de los esquemas, la validación previa comprueba lo que depende del conjunto: nombres repetidos, nombres citados que no existen, fechas futuras y pagos a uno mismo.
- Para saber si la base está vacía se cuentan las filas de las tres tablas; es la única consulta directa del módulo y solo lee.
- `--demo` usa el reloj del sistema, el mismo que la aplicación.
- El README añade a las limitaciones pedidas las que constan en esta bitácora: sin migraciones, sin cuentas, cabecera `Allow` incompleta, `/docs` con recursos de internet, líneas de error en la consola del navegador y la carga interrumpida.

### Problemas resueltos

- **Conteo falso de marcadores.** La búsqueda de `TODO` con `Select-String` devolvió 13 coincidencias, porque no distingue mayúsculas y encontró la palabra «todo». Repetida distinguiendo mayúsculas: ninguna coincidencia.

Ninguna ejecución de la aplicación falló.


## Paso 16 — Arranque desde cero en una copia limpia y cierre de la bitácora (2026-12-07)

### Petición resumida

Demostrar que el proyecto arranca desde cero en una copia limpia (sin `.venv`, sin base de datos y sin `.env`), comprobar en ella la demostración contra las cifras del README y el fallo de `run.py --demo` con un dato inválido, borrar la copia, entregar el listado final de archivos y cerrar esta bitácora con un resumen de todo el proceso. Sin modificar el código de la aplicación.

Junto con el encargo, el responsable del producto aprobó el Paso 15 tras cargar él la demostración sobre una base vacía temporal y ver en la interfaz los saldos, los pagos sugeridos y el total del oráculo. Decidió además que el cambio de la sección 6.3 del PRD se queda anotado en esta bitácora, sin crear un historial dentro del PRD.

### Lo que se hizo

- Se entregó el plan y seis preguntas, y se esperó la respuesta.
- Se copió el proyecto a la carpeta temporal de la sesión con `robocopy`, excluyendo `.venv`, `__pycache__`, `.playwright-mcp`, `.claude`, las bases de datos y `.env`: 40 archivos. Se comprobó que la copia no tenía entorno, base, `.env` ni cachés.
- Se ejecutaron en la copia, en este orden, las pruebas de la tabla.
- Se borró la copia y los scripts de comprobación; no quedó ningún proceso ni el puerto 8000 ocupado.
- Se añadió al README una línea en «Qué se verificó y qué no» con el arranque desde cero.
- No se modificó ningún archivo de código de la aplicación ni el PRD.

| Prueba en la copia | Resultado |
| --- | --- |
| `python run.py --check` desde cero | Creó `.venv`, instaló las 15 dependencias, creó la base vacía y terminó con «Comprobación superada», código 0, en 20.9 segundos en total |
| `python run.py --check` otra vez | No reinstaló; «Comprobación superada», código 0, en 2.4 segundos |
| `--demo --check` con el monto de «Pizza del viernes» en 0 | «Comprobación fallida: no se pudieron cargar los datos de demostración…», código 1, ninguna línea «Servidor: arrancando», puerto libre, base con 0 roomies, 0 gastos y 0 pagos |
| `--demo --check` con días de antigüedad −1 (fecha futura) | Lo mismo: código 1, sin arrancar el servidor y base vacía |
| Restaurar `app/demo_data.py` en la copia | SHA-256 idéntico al del proyecto |
| `python run.py --demo --check` | «Datos de demostración: cargados (3 roomies, 6 gastos y 1 pago).», «Comprobación superada», código 0 |
| API de la copia frente a las cifras del README | 8 de 8: roomies, seis gastos y un pago, saldos +517549, −103500 y −414049 (suma 0), pagos sugeridos Sofía → Ana 414049 y Luis → Ana 103500, total 1544350, las cinco categorías y 14 endpoints |

Las cifras esperadas de la última prueba se leyeron del propio `README.md` de la copia, en pesos, y se convirtieron a centavos con enteros.

Proyecto original tras las pruebas: el SHA-256 de `data/cuentasclaras.db` es el mismo al empezar y al terminar (`D1778E2F…D17463D7`) y `python run.py --check` sigue terminando con «Comprobación superada». Ninguna ejecución abrió el navegador.

### Decisiones

Del responsable del producto:

- Se autoriza instalar fuera del proyecto solo dentro de la copia temporal de este paso, que se borra al terminar.
- La copia excluye también `__pycache__/`, `.playwright-mcp/` y `.claude/`.
- El dato inválido se prueba antes de la demostración, sobre la base vacía que deja el primer `--check`, y en dos casos: monto 0 y fecha futura.
- Una sola línea nueva en el README, con el sistema y la versión de Python, y solo si la prueba sale bien.
- El listado final separa lo que se entrega de lo que existe en la carpeta y no se entrega.
- Se informa del tiempo de preparación del entorno.
- El proyecto original no se toca durante las pruebas; al terminar se comprueban el SHA-256 de su base y su `--check`.
- El resumen final incluye los 17 pasos, las decisiones distintas de la recomendación del asistente, los problemas con su corrección, las cifras del proyecto y lo que queda sin verificar.

Del asistente, en puntos no listados:

- La copia se hizo en la carpeta temporal de la sesión, que está dentro de la carpeta temporal del sistema.
- El dato inválido se alteró editando `app/demo_data.py` en la copia y se restauró copiando el archivo del proyecto, no deshaciendo la edición, para poder comparar los dos por SHA-256.
- La base de la copia se contó con `sqlite3` en modo de solo lectura.
- El tiempo de 20.9 segundos no se da en el README como garantía: se mide en un equipo donde pip pudo usar su caché de descargas, y por eso la línea añade que depende de la conexión y del equipo.

### Problemas resueltos

- **Acentos rotos en una tabla de comprobación.** El script que compara la API con el README se ejecutó con Python en modo aislado, que ignora la variable de codificación de la consola, y mostró «Sof�a». Los datos comparados eran correctos (8 de 8); el defecto es del script del asistente y no de la aplicación.
- **«Código de salida 1» al copiar.** Lo devuelve `robocopy` cuando copia archivos sin errores; cualquier valor menor que 8 es correcto.

Ninguna prueba en limpio falló.


## Resumen final del proyecto

### Los 17 pasos

| Paso | Fecha | Qué se hizo |
| --- | --- | --- |
| 0 | 2026-12-06 | Reglas de trabajo en `CLAUDE.md` y apertura de esta bitácora. |
| 1 | 2026-12-06 | PRD: 18 requisitos funcionales, 12 no funcionales, 14 endpoints y 26 supuestos. |
| 2 | 2026-12-06 | Dependencias con versión comprobada por instalación y entorno virtual `.venv`. |
| 3 | 2026-12-06 | Estructura del proyecto, configuración y aplicación mínima con el endpoint de salud. |
| 4 | 2026-12-06 | `run.py` como único comando de arranque, con `--check` y `--no-browser`. |
| 5 | 2026-12-06 | Persistencia: modelos, motor, sesión inyectable y creación de tablas. |
| 6 | 2026-12-06 | Cálculos puros: reparto, saldos y pagos sugeridos. |
| 7 | 2026-12-06 | Roomies de punta a punta y manejo global de errores con formato único. |
| 8 | 2026-12-06 | Gastos de punta a punta, con el reloj inyectable. |
| 9 | 2026-12-06 | Pagos, saldos y resumen: la API queda completa. |
| 10 | 2026-12-06 | Auditoría del backend: 30 respuestas 500 encontradas y corregidas. |
| 11 | 2026-12-06 | Diseño de la página y maqueta estática. |
| 12 | 2026-12-06 | `app.js`: Roomies y Gastos conectados con la API. |
| 13 | 2026-12-06 | Saldos, Pagos y Resumen conectados, y estados de la página. |
| 14 | 2026-12-06 | Auditoría de la interfaz y de la accesibilidad: defectos D1 a D11. |
| 15 | 2026-12-07 | Datos de demostración (`--demo`) y `README.md`. |
| 16 | 2026-12-07 | Arranque desde cero en una copia limpia y cierre de la bitácora. |

### Decisiones en las que el responsable del producto eligió algo distinto de la recomendación del asistente

Solo figuran las que esta bitácora registra de forma expresa.

- **Paso 1, reglas de negocio.** No aceptó: montos decimales en la API (eligió enteros de centavos), tope de 999 999.99, rechazar el gasto cuyo único participante es quien pagó, unicidad del nombre sin distinguir acentos, baja lógica de roomies con saldo en cero, mínimo de dos roomies para registrar un gasto, resumen con rango de fechas y 409 para toda regla de negocio.
- **Paso 12.** El navegador solo valida el formato del monto: se quitaron `maxlength` y `max`, aunque el plan del asistente impedía elegir una fecha futura en el formulario.
- **Paso 13.** De los mensajes que el asistente propuso cambiar, «Debe ser un número entero.» y «No existen estos roomies: 4.» se quedaron como estaban; en lugar del primero, se deshabilitó «Guardar gasto» mientras no haya roomies.
- **Paso 15.** La entrega no incluye el archivo de la base (el asistente recomendaba dejarlo y explicarlo); `--demo` no se ejecutó sobre la base real (recomendaba hacerlo comparando el SHA-256); y añadió la validación de todos los datos antes de la primera escritura.
- **Paso 16.** El dato inválido se probó en dos casos, monto 0 y fecha futura (el asistente recomendaba solo el monto).

### Problemas encontrados y su corrección

- **Paso 1.** El conteo de endpoints dio 26 en lugar de 14 por un patrón de búsqueda demasiado amplio; se repitió exigiendo método y prefijo.
- **Paso 3.** Detener el servidor en Windows exige cerrar el árbol de procesos; se usa `taskkill /PID <id> /T /F`.
- **Paso 4.** `argparse` escribía en inglés; las opciones se interpretan con código propio.
- **Paso 7.** Un comando de inspección falló al leer `app.routes`; las rutas se leen del esquema OpenAPI.
- **Paso 10, auditoría del backend (D1 a D9).** D1, identificador mayor de 64 bits: 500 → tratado como inexistente en `app/services/identifiers.py`. D2, decenas de miles de participantes: 500 → consultas por lotes. D3, carácter Unicode suelto: 500 → 422. D4, cuerpo ilegible: 400 `http_error` → 422. D5, identificadores como `1_0` aceptados → tipo `IdText`. D6, nombres invisibles y caracteres de control → 422, con regla nueva en el PRD. D7, textos en inglés en `/docs` → en español. D8, `name_key` más largo que 40 → se ajustó el PRD. D9, cabecera `Allow` incompleta → no se corrige.
- **Paso 11.** El navegador pedía `/favicon.ico` (404): se añadió `favicon.svg`. La herramienta de navegador escribe en `.playwright-mcp/` dentro del proyecto: se añadió a `.gitignore` y se borra tras cada uso.
- **Paso 12, incidencia del responsable del producto.** Sus pruebas manuales se ejecutaron por error sobre la base real y dejaron el roomie «Dani» y el gasto «Internet». En el Paso 13 se eliminaron por la API y la base volvió a su contenido; los identificadores consumidos no se recuperan. Para que no se repita, `run.py` imprime la línea «Base de datos:» y las pruebas manuales empiezan por comprobarla.
- **Paso 14, auditoría de la interfaz (D1 a D11).** D1, desborde a 360 px con textos largos (hasta 1594 px) → 345 px. D2, avisos de error sin límite → máximo tres, sin duplicados y Escape los cierra. D3, foco perdido tras «Registrar este pago» → va a «Pagos sugeridos». D4, cambio de nombre a medias perdido al repintar → se conserva. D5, doble envío con dos Intro → una sola petición. D6, pantalla atrasada si la actualización falla tras guardar → mensaje propio, aviso fijo y reintento. D7, botón deshabilitado a 3.05 a 1 → 6.2 a 1. D8, avisos sin región viva → región viva. D9, `aria-invalid` en un `fieldset` → quitado. D10, aviso de sin conexión de 167 px → 67 px. D11, copia atrasada de `app.js` en la caché → `Cache-Control: no-cache`.
- **Paso 15, cambio de sesión.** La sesión anterior agotó su contexto. La nueva empezó leyendo completos `CLAUDE.md`, el PRD y esta bitácora antes de actuar; no se perdió ninguna decisión, porque «Estado actual» y la bitácora se actualizaron al cerrar cada paso.
- **Pasos 2, 4, 10, 13, 15 y 16.** Fallos de los comandos o scripts de comprobación del asistente (salidas recortadas, comillas de PowerShell, codificación de la consola, un conteo de «TODO» que no distinguía mayúsculas); ninguno afectó a la aplicación y todos se repitieron corregidos.

### Cifras del proyecto

- **API:** 14 endpoints bajo `/api/v1`, comprobados en `/openapi.json`.
- **Base de datos:** 4 tablas (`roommates`, `expenses`, `expense_participants` y `payments`).
- **PRD:** 18 requisitos funcionales con 114 criterios de aceptación, 12 requisitos no funcionales y 26 supuestos.
- **Dependencias:** 15 con versión fija, 4 directas y 11 transitivas.
- **Archivos que se entregan:** 40. De ellos, 27 de Python con 3314 líneas (incluido `run.py`, con 516), 4 de la interfaz con 2654 líneas (`app.js` 1432, `styles.css` 901, `index.html` 317 y `favicon.svg` 4) y 4 de documentación (`README.md`, `CLAUDE.md`, el PRD y esta bitácora). Las líneas se contaron antes de escribir este cierre.
- **Pruebas automáticas:** ninguna; no forman parte de esta actividad.

### Lo que queda sin verificar

- **macOS y Linux.** `run.py` nunca se ha ejecutado fuera de Windows.
- **Python 3.11, 3.12 y 3.13.** Solo se ha ejecutado con Python 3.14.4; la versión mínima sale de los metadatos de las dependencias. El aviso de versión insuficiente se probó con una versión simulada.
- **Otro equipo.** La copia limpia se probó en el mismo equipo del desarrollo, donde pip pudo usar su caché de descargas. No se ha probado en un equipo distinto ni se ha medido la instalación con una conexión lenta.
- **El paquete de entrega.** El archivo que prepare el responsable del producto no se ha probado; la copia de este paso se hizo con las mismas exclusiones.
- **Lector de pantalla real.** La región de avisos no se ha comprobado con uno.
- **Firefox.** Lo verificó el responsable del producto con el motor Firefox 150 automatizado; el asistente no lo ejecutó, y no consta una pasada a mano en un Firefox de escritorio.
- **Parada con Ctrl+C.** No se pudo probar desde las sesiones del asistente; en las pruebas el servidor se detuvo cerrando el árbol de procesos.
- **Uso manual de la interfaz por el asistente.** Sus recorridos rellenan campos y pulsan botones por programa; las pruebas a mano las hizo el responsable del producto.
- **Fallo al guardar a medias en la carga de demostración.** El mensaje con las instrucciones para volver a una base vacía está escrito, pero no se ha visto en ejecución.
- **Código `http_error`.** Ninguna prueba lo ha provocado.
- **Limitaciones conocidas que no se corrigen:** el pago sugerido mayor de $999,999.99 y la cabecera `Allow` incompleta de un 405; constan en el README.
