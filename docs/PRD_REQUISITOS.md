# CuentasClaras — Documento de requisitos (PRD)

- **Versión:** 1.0
- **Fecha:** 2026-12-06
- **Estado:** aprobado por el responsable del producto como contrato del desarrollo.

Este documento fija qué hace CuentasClaras y cómo se comprueba. Cualquier cambio posterior se hace primero aquí y se anota en `docs/BITACORA.md`.

## 1. Descripción y alcance

### 1.1 Descripción

CuentasClaras es una aplicación web de un solo propósito: dividir gastos entre roomies, es decir, personas que comparten departamento. Permite registrar quién pagó cada gasto y entre quiénes se reparte, calcula cuánto debe cada roomie o cuánto le deben, propone los pagos que saldan las cuentas y registra los pagos que los roomies se hacen entre sí.

### 1.2 Contexto de uso

- Se ejecuta en local, en un solo equipo, para un solo hogar.
- No hay cuentas de usuario ni contraseñas: quien abre la aplicación puede hacer todo.
- La moneda es el peso mexicano.

### 1.3 Dentro del alcance

1. Roomies: alta por nombre, cambio de nombre y eliminación.
2. Gastos compartidos: alta, listado con filtros, edición y eliminación.
3. Reparto de cada gasto a partes iguales entre sus participantes.
4. Saldos por roomie y propuesta de pagos para saldar las cuentas.
5. Pagos entre roomies: alta, listado y eliminación.
6. Resumen: total gastado y total por categoría.

### 1.4 Fuera del alcance

- Repartos por porcentaje o por montos distintos.
- Varias monedas.
- Gastos recurrentes.
- Fotos de recibos o cualquier archivo adjunto.
- Varios departamentos u hogares.
- Cobros reales o conexión con bancos y servicios de pago.
- Cuentas de usuario, contraseñas y permisos.
- Baja lógica de roomies y estados «activo» o «inactivo».
- Edición de pagos.
- Paginación y búsqueda por texto.
- Pruebas automáticas: corresponden a una segunda actividad (véase RNF-07).

### 1.5 Glosario

| Término | Significado |
| --- | --- |
| Roomie | Persona que comparte el departamento. En el código, `roommate`. |
| Gasto | Compra o cargo que pagó un roomie y que se reparte entre uno o más roomies. En el código, `expense`. |
| Participante | Roomie entre quienes se reparte un gasto. |
| Parte | Lo que le toca a un participante en un gasto. En el código, `share`. |
| Pago | Dinero que un roomie le entrega a otro para reducir una deuda. En el código, `payment`. |
| Movimiento | Cualquier gasto o pago en el que interviene un roomie. |
| Saldo | Posición neta de un roomie. Positivo significa que le deben; negativo, que debe. En el código, `balance`. |
| Pago sugerido | Pago que la aplicación propone para saldar las cuentas. Todavía no está registrado. |
| Centavos | Unidad en la que se maneja todo el dinero: $1.00 son 100 centavos. |

## 2. Requisitos funcionales

Cada requisito lleva criterios de aceptación (CA) comprobables. Los códigos de estado y los códigos de error que se citan están definidos en la sección 5.

### RF-01 Alta de roomie

Se da de alta un roomie indicando solo su nombre.

- **CA-01.1** Al nombre se le quitan los espacios sobrantes: los del principio y el final se eliminan y cada grupo de espacios interiores se reduce a uno. «  Ana   María » se guarda como «Ana María».
- **CA-01.2** Tras esa limpieza, el nombre debe tener entre 1 y 40 caracteres. Un nombre vacío, formado solo por espacios o de 41 caracteres o más se rechaza con 422.
- **CA-01.3** El nombre es único sin distinguir mayúsculas: si existe «Ana», el alta de «ana» o «ANA» se rechaza con 409 y código `roommate_name_taken`.
- **CA-01.4** Los acentos sí distinguen: «Sofia» y «Sofía» pueden existir a la vez.
- **CA-01.5** Un alta correcta responde 201 con el identificador asignado y el nombre guardado, que conserva las mayúsculas y minúsculas escritas.
- **CA-01.6** No hay número máximo de roomies.
- **CA-01.7** El nombre no admite caracteres de control: si contiene alguno, se rechaza con 422. Los tabuladores y los saltos de línea no cuentan aquí, porque se tratan como espacios (CA-01.1). Un nombre sin ningún carácter visible, por ejemplo formado solo por espacios de ancho cero, se trata como vacío y se rechaza con 422.

### RF-02 Listado de roomies

- **CA-02.1** Se listan todos los roomies, ordenados por identificador ascendente.
- **CA-02.2** Sin roomies, la respuesta es una lista vacía y la interfaz muestra un mensaje que lo indica.

### RF-03 Cambio de nombre de un roomie

- **CA-03.1** El nombre nuevo cumple las mismas reglas que en el alta (CA-01.1 a CA-01.4 y CA-01.7).
- **CA-03.2** La unicidad no se compara contra el propio roomie: cambiar «ana» por «Ana» en el mismo roomie se acepta.
- **CA-03.3** Si el nombre nuevo coincide con el de otro roomie, se rechaza con 409 y `roommate_name_taken`.
- **CA-03.4** Si el roomie no existe, se responde 404 con `roommate_not_found`.
- **CA-03.5** Tras el cambio, el nombre nuevo aparece en gastos, pagos, saldos y pagos sugeridos, porque estos guardan el identificador y no el nombre.

### RF-04 Eliminación de un roomie

- **CA-04.1** Un roomie sin movimientos se elimina de forma definitiva y la respuesta es 204.
- **CA-04.2** Un roomie tiene movimientos si pagó algún gasto, participa en algún gasto, hizo algún pago o recibió algún pago. En ese caso la eliminación se rechaza con 409 y `roommate_has_movements`, y nada cambia.
- **CA-04.3** No existe baja lógica ni estado «inactivo».
- **CA-04.4** Tras eliminar un roomie, su nombre queda libre para un alta nueva.
- **CA-04.5** Si el roomie no existe, se responde 404 con `roommate_not_found`.

### RF-05 Registro de un gasto

Un gasto tiene concepto, monto, fecha, categoría, quién pagó y participantes.

- **CA-05.1** Concepto (`description`): entre 1 y 100 caracteres tras recortar los espacios del principio y del final. Fuera de ese rango, 422.
- **CA-05.2** Monto (`amount_cents`): número entero de centavos entre 1 y 99 999 999. Un valor fuera de rango, con decimales, enviado como texto o ausente se rechaza con 422.
- **CA-05.3** Categoría (`category`): obligatoria y limitada a `renta`, `servicios`, `despensa`, `limpieza` y `otros`. Cualquier otro valor, 422.
- **CA-05.4** Fecha (`date`): formato `AAAA-MM-DD`. Es opcional en la API; si no se envía, se usa la fecha de hoy. Un formato distinto o una fecha imposible se rechaza con 422.
- **CA-05.5** La fecha nunca puede ser futura: una fecha posterior a hoy se rechaza con 400 y `future_date`. La fecha de hoy se acepta. No hay límite inferior.
- **CA-05.6** «Hoy» es la fecha local del servidor, obtenida a través del reloj inyectable (sección 6.4).
- **CA-05.7** Quién pagó (`paid_by_id`): obligatorio; debe ser un roomie existente. Si no existe, 400 con `unknown_roommate`.
- **CA-05.8** Participantes (`participant_ids`): lista con al menos un identificador y sin repetidos. Una lista vacía o con repetidos se rechaza con 422. Si algún identificador no corresponde a un roomie existente, 400 con `unknown_roommate`.
- **CA-05.9** Quien paga no tiene que ser participante.
- **CA-05.10** Se permite un gasto cuyo único participante es quien lo pagó. No hay mínimo de dos roomies para registrar un gasto.
- **CA-05.11** Un alta correcta responde 201 con el gasto completo, incluidas sus partes calculadas (RF-06).
- **CA-05.12** El concepto no admite caracteres de control, incluidos los tabuladores y los saltos de línea que queden en su interior tras recortar los extremos: si contiene alguno, se rechaza con 422. Un concepto sin ningún carácter visible se trata como vacío y se rechaza con 422.

### RF-06 Reparto a partes iguales

- **CA-06.1** Cada gasto se reparte a partes iguales entre sus participantes. No hay otro tipo de reparto.
- **CA-06.2** Con monto `M` y `n` participantes, cada parte es el cociente entero de `M` entre `n`. Los centavos sobrantes (el resto de la división) se dan de uno en uno a los participantes en orden de identificador ascendente.
- **CA-06.3** Ejemplo: 100000 centavos entre los identificadores 1, 2 y 3 dan 33334, 33333 y 33333.
- **CA-06.4** Ejemplo: 1 centavo entre los identificadores 4, 5 y 9 da 1, 0 y 0.
- **CA-06.5** La suma de las partes es siempre exactamente el monto del gasto.
- **CA-06.6** Las partes no se guardan en la base de datos: se calculan cada vez a partir del monto y de los participantes.

### RF-07 Listado y filtros de gastos

- **CA-07.1** El listado muestra, de cada gasto, concepto, monto, fecha, categoría, quién pagó, participantes y partes.
- **CA-07.2** El orden es por fecha descendente; entre gastos de la misma fecha, por identificador descendente.
- **CA-07.3** Filtros disponibles: categoría, quién pagó, participante, fecha desde y fecha hasta. Los dos extremos del rango de fechas son inclusivos.
- **CA-07.4** Los filtros son combinables: un gasto aparece solo si cumple todos los filtros enviados.
- **CA-07.5** Sin filtros se devuelven todos los gastos. No hay paginación ni búsqueda por texto.
- **CA-07.6** Un filtro con valor inválido (categoría fuera de la lista, fecha mal formada, identificador no entero) se rechaza con 422.
- **CA-07.7** Si la fecha desde es posterior a la fecha hasta, se rechaza con 400 y `invalid_date_range`.
- **CA-07.8** Filtrar por un roomie que no existe devuelve una lista vacía con 200.
- **CA-07.9** Si ningún gasto cumple los filtros, la interfaz muestra un mensaje que lo indica.

### RF-08 Edición de un gasto

- **CA-08.1** Se puede cambiar cualquier campo del gasto: concepto, monto, fecha, categoría, quién pagó y participantes.
- **CA-08.2** La edición es parcial: los campos que no se envían conservan su valor. En particular, no enviar la fecha no la cambia a hoy.
- **CA-08.3** Los campos enviados cumplen las mismas reglas que en el alta (RF-05), incluida la de caracteres del concepto (CA-05.12).
- **CA-08.4** Si se envía `participant_ids`, la lista nueva sustituye por completo a la anterior.
- **CA-08.5** Una petición sin ningún campo se rechaza con 422.
- **CA-08.6** Tras la edición, las partes, los saldos, los pagos sugeridos y el resumen reflejan los datos nuevos.
- **CA-08.7** Si el gasto no existe, se responde 404 con `expense_not_found`.

### RF-09 Eliminación de un gasto

- **CA-09.1** El gasto se elimina de forma definitiva, junto con su lista de participantes, y la respuesta es 204.
- **CA-09.2** Tras la eliminación, los saldos, los pagos sugeridos y el resumen dejan de contarlo.
- **CA-09.3** Si el gasto no existe, se responde 404 con `expense_not_found`.

### RF-10 Saldos

- **CA-10.1** El saldo de cada roomie se calcula así: lo que pagó en gastos, menos la suma de sus partes, más los pagos que hizo, menos los pagos que recibió.
- **CA-10.2** Un saldo positivo significa que al roomie le deben; uno negativo, que debe; cero, que está al corriente.
- **CA-10.3** La suma de los saldos de todos los roomies es siempre cero.
- **CA-10.4** Se listan todos los roomies, también los de saldo cero, por identificador ascendente.
- **CA-10.5** Ejemplo: el roomie 1 paga un gasto de 100000 centavos repartido entre 1, 2 y 3. Los saldos son +66666, −33333 y −33333. Si después el roomie 2 le paga 33333 al roomie 1, quedan en +33333, 0 y −33333.
- **CA-10.6** La interfaz muestra cada saldo como «le deben $X», «debe $X» o «al corriente».

### RF-11 Pagos sugeridos

- **CA-11.1** La propuesta se calcula con un algoritmo voraz: el roomie que más debe le paga al roomie al que más le deben el menor de los dos importes; se actualizan ambos saldos y se repite hasta que todos queden en cero.
- **CA-11.2** Los empates se resuelven por identificador ascendente, tanto entre deudores como entre acreedores.
- **CA-11.3** Con `n` roomies, la propuesta tiene como máximo `n − 1` pagos. No se garantiza el mínimo absoluto de transferencias.
- **CA-11.4** Todos los pagos sugeridos tienen un importe mayor que cero, y quien paga es distinto de quien recibe.
- **CA-11.5** Si se registran todos los pagos sugeridos, todos los saldos quedan en cero.
- **CA-11.6** Si todos los saldos son cero, la propuesta es una lista vacía y la interfaz muestra que las cuentas están saldadas.
- **CA-11.7** Ejemplo: con saldos +5000 (roomie 1), −3000 (roomie 2) y −2000 (roomie 3), la propuesta es: 2 paga 3000 a 1, y 3 paga 2000 a 1.
- **CA-11.8** Los pagos sugeridos son un cálculo: no se guardan ni afectan a los saldos hasta que se registran.
- **CA-11.9** Cada pago sugerido tiene en la interfaz un botón que lo registra como pago con esos mismos roomies e importe y con la fecha de hoy.

### RF-12 Registro de un pago

Un pago tiene quién paga, quién recibe, monto y fecha.

- **CA-12.1** Quién paga (`from_roommate_id`) y quién recibe (`to_roommate_id`) son obligatorios y deben ser roomies existentes. Si alguno no existe, 400 con `unknown_roommate`.
- **CA-12.2** Deben ser dos roomies distintos: pagarse a sí mismo se rechaza con 400 y `same_roommate_payment`.
- **CA-12.3** El monto (`amount_cents`) sigue la misma regla que en los gastos (CA-05.2).
- **CA-12.4** La fecha (`date`) sigue las mismas reglas que en los gastos (CA-05.4 a CA-05.6): opcional, hoy por defecto y nunca futura.
- **CA-12.5** El monto puede superar la deuda de quien paga; en ese caso los saldos cambian de signo.
- **CA-12.6** Un alta correcta responde 201 con el pago, y los saldos y los pagos sugeridos lo reflejan de inmediato.

### RF-13 Listado y eliminación de pagos

- **CA-13.1** Se listan todos los pagos por fecha descendente; entre pagos de la misma fecha, por identificador descendente. No hay filtros.
- **CA-13.2** Un pago se elimina de forma definitiva y la respuesta es 204; los saldos dejan de contarlo.
- **CA-13.3** Los pagos no se editan: para corregir uno, se elimina y se registra de nuevo.
- **CA-13.4** Si el pago no existe, se responde 404 con `payment_not_found`.

### RF-14 Resumen

- **CA-14.1** El resumen muestra el total gastado y el total por categoría.
- **CA-14.2** Abarca siempre todo el historial; no admite filtros.
- **CA-14.3** Muestra siempre las cinco categorías, también las que están en cero, en este orden: renta, servicios, despensa, limpieza, otros.
- **CA-14.4** El total gastado es la suma de los cinco totales por categoría.
- **CA-14.5** Los pagos entre roomies no cuentan como gasto.
- **CA-14.6** Sin gastos, todos los importes son cero.

### RF-15 Estado del servicio y documentación de la API

- **CA-15.1** `GET /api/v1/health` responde 200 con `{"status": "ok"}`.
- **CA-15.2** La documentación interactiva de la API está activa en `/docs` y lista los 14 endpoints de la sección 5.5.
- **CA-15.3** `/docs` es la única página que puede cargar recursos de internet.

### RF-16 Interfaz de una sola página

- **CA-16.1** La interfaz se sirve en `/` y es una sola página con cinco secciones: Roomies, Gastos, Saldos, Pagos y Resumen.
- **CA-16.2** Todas las operaciones de RF-01 a RF-14 se pueden hacer desde la interfaz sin recargar la página.
- **CA-16.3** Tras cada alta, edición o eliminación, las secciones afectadas se actualizan solas.
- **CA-16.4** El dinero se muestra siempre en pesos con dos decimales y separador de miles, con el formato «$1,234.50».
- **CA-16.5** Los montos se escriben en pesos, con hasta dos decimales, y la interfaz los convierte a centavos sin usar aritmética de punto flotante. Un monto con más de dos decimales, no numérico o fuera de rango se rechaza con un mensaje junto al campo.
- **CA-16.6** Los formularios de gasto y de pago proponen la fecha de hoy.
- **CA-16.7** Cuando la API responde con un error, la interfaz muestra en la página el texto de `message` y, si los hay, los mensajes de `details`.
- **CA-16.8** Las eliminaciones piden confirmación dentro de la propia página, sin diálogos nativos del navegador.
- **CA-16.9** Todos los textos visibles están en español.
- **CA-16.10** Los controles, las listas, las filas y los mensajes llevan un atributo `data-testid` (sección 6.4).
- **CA-16.11** La página no hace ninguna petición a un origen distinto del propio servidor.

### RF-17 Errores uniformes

- **CA-17.1** Toda respuesta de error de la API tiene el formato único de la sección 5.3, incluidos los errores de validación del esquema.
- **CA-17.2** Los mensajes de error están en español.
- **CA-17.3** Un error no previsto responde 500 con `internal_error` y un mensaje genérico, sin trazas ni detalles internos. La traza se escribe solo en la consola del servidor.
- **CA-17.4** Una petición rechazada no modifica ningún dato.

### RF-18 Arranque y datos de demostración

- **CA-18.1** La aplicación arranca con un solo comando, `python run.py`, y muestra en la consola la dirección en la que queda disponible.
- **CA-18.2** Si la base de datos no existe, se crea sola al arrancar, con todas sus tablas.
- **CA-18.3** `python run.py --demo` carga datos de demostración antes de arrancar: al menos tres roomies, al menos un gasto de cada categoría y al menos un pago, con fechas calculadas respecto a hoy y nunca futuras.
- **CA-18.4** Los datos de demostración solo se cargan si la base de datos está vacía. Si ya contiene datos, no se toca y la consola lo avisa.
- **CA-18.5** Los datos se conservan entre un arranque y el siguiente.
- **CA-18.6** Preparación automática del entorno. `run.py` solo usa la biblioteca estándar y, antes de arrancar, comprueba que Python sea 3.11 o superior, crea `.venv` si falta, lo recrea si está dañado e instala en él las dependencias de `requirements.txt`. Si ya están instaladas y `requirements.txt` no ha cambiado, no reinstala. Una versión de Python insuficiente o un puerto ocupado detienen el arranque con un mensaje claro y código de salida distinto de 0.
- **CA-18.7** Apertura del navegador. Cuando el endpoint de salud responde, `run.py` abre el navegador en la interfaz (`/`). Mientras la interfaz no exista, abre `/docs`.
- **CA-18.8** Opción `--check`. `python run.py --check` prepara el entorno, arranca el servidor, consulta el endpoint de salud, informa del resultado y detiene el servidor, sin abrir el navegador. Si todo es correcto, la última línea de la salida es exactamente «Comprobación superada» y el código de salida es 0. Si algo falla, la última línea indica qué falló y el código de salida es 1.
- **CA-18.9** Opción `--no-browser`. `python run.py --no-browser` arranca el servidor sin abrir el navegador.

## 3. Requisitos no funcionales

- **RNF-01 Ejecución local.** Por defecto escucha solo en `127.0.0.1`, en el puerto 8000; ambos son configurables. Sirve a un solo hogar sin cuentas ni contraseñas.
- **RNF-02 Pila.** Python 3.11 o superior; verificado únicamente en 3.14.4. FastAPI, SQLite con SQLAlchemy y validación con Pydantic. Las versiones de las librerías se comprobaron por instalación en el Paso 2 y están fijadas en `requirements.txt`; no se tomaron de memoria. La versión mínima de Python es la más alta de las que declaran, en su campo Requires-Python, los 15 paquetes instalados.
- **RNF-03 Interfaz sin dependencias.** HTML, CSS propio y JavaScript nativo. No se usan frameworks de interfaz, preprocesadores de CSS ni recursos cargados desde un CDN. La única excepción es la página `/docs`.
- **RNF-04 Instalación contenida.** Todo se instala dentro de la carpeta del proyecto, en un entorno virtual `.venv`. No se usa git ni se instala nada fuera sin autorización del responsable del producto.
- **RNF-05 Persistencia.** Los datos se guardan en un archivo SQLite. La base se crea sola al arrancar; no hay migraciones.
- **RNF-06 Exactitud del dinero.** Todo importe se maneja como entero de centavos en la base de datos, en los servicios y en la API. No se usa punto flotante para dinero en ninguna capa. Solo la interfaz convierte a pesos.
- **RNF-07 Preparación para pruebas.** El diseño debe permitir las pruebas con Pytest y Playwright de la segunda actividad (sección 6.4). En esta actividad no se escriben pruebas automáticas; solo se deja la carpeta `tests/`.
- **RNF-08 Idioma.** Documentación y textos de la aplicación en español; identificadores del código, rutas y campos de la API en inglés.
- **RNF-09 Seguridad básica.** Todas las reglas se validan en el servidor, aunque la interfaz también valide. La interfaz inserta los datos como texto, nunca como HTML. Las consultas pasan por el ORM. Los errores 500 no exponen trazas.
- **RNF-10 Usabilidad.** La página se puede usar en ventanas de 360 px de ancho o más, cada campo tiene su etiqueta y todas las operaciones se pueden hacer con el teclado.
- **RNF-11 Código completo.** No se entregan `TODO`, funciones vacías ni fragmentos pendientes.
- **RNF-12 Navegadores.** Versiones actuales de Chromium y Firefox.

## 4. Modelo de datos

### 4.1 Entidades

- Un **roomie** puede pagar muchos gastos, participar en muchos gastos y hacer o recibir muchos pagos.
- Un **gasto** lo paga exactamente un roomie y tiene uno o más participantes.
- Un **pago** va de un roomie a otro distinto.

### 4.2 Tablas

Los identificadores son enteros autoincrementales y no se reutilizan tras una eliminación.

**`roommates`**

| Columna | Tipo | Reglas |
| --- | --- | --- |
| `id` | entero | Clave primaria autoincremental. |
| `name` | texto (40) | Obligatorio. Nombre tal como se muestra. |
| `name_key` | texto, sin longitud fija | Obligatorio y único. Nombre en minúsculas, usado solo para comprobar la unicidad sin distinguir mayúsculas; conserva los acentos. Puede ser más largo que el nombre, porque al pasar a minúsculas algunas letras se expanden: «ß» equivale a «ss», de modo que «Straße» y «STRASSE» cuentan como el mismo nombre. |

**`expenses`**

| Columna | Tipo | Reglas |
| --- | --- | --- |
| `id` | entero | Clave primaria autoincremental. |
| `description` | texto (100) | Obligatorio. |
| `amount_cents` | entero | Obligatorio. Entre 1 y 99 999 999. |
| `date` | fecha | Obligatoria. |
| `category` | texto | Obligatoria. Uno de `renta`, `servicios`, `despensa`, `limpieza`, `otros`. |
| `paid_by_id` | entero | Obligatorio. Clave foránea a `roommates.id`. |

**`expense_participants`**

| Columna | Tipo | Reglas |
| --- | --- | --- |
| `expense_id` | entero | Clave foránea a `expenses.id`. Se borra en cascada con el gasto. |
| `roommate_id` | entero | Clave foránea a `roommates.id`. |

La clave primaria es el par (`expense_id`, `roommate_id`), lo que impide participantes repetidos.

**`payments`**

| Columna | Tipo | Reglas |
| --- | --- | --- |
| `id` | entero | Clave primaria autoincremental. |
| `from_roommate_id` | entero | Obligatorio. Clave foránea a `roommates.id`. Quien paga. |
| `to_roommate_id` | entero | Obligatorio. Clave foránea a `roommates.id`. Quien recibe. Distinto de `from_roommate_id`. |
| `amount_cents` | entero | Obligatorio. Entre 1 y 99 999 999. |
| `date` | fecha | Obligatoria. |

### 4.3 Datos calculados

No se guardan en la base de datos; se calculan en cada consulta con funciones puras (sección 6.1):

- **Partes de un gasto**, según RF-06.
- **Saldo de un roomie** = lo que pagó en gastos − sus partes + pagos que hizo − pagos que recibió (RF-10).
- **Pagos sugeridos**, según RF-11.
- **Totales del resumen**, según RF-14.

### 4.4 Reglas de integridad

- SQLite se usa con las claves foráneas activadas.
- Las claves foráneas hacia `roommates` no borran en cascada: la base de datos impide eliminar un roomie con movimientos, además de la comprobación del servicio (RF-04).
- Gastos, pagos y roomies se borran de forma definitiva; no hay columnas de estado ni de borrado lógico.
- Los límites de `amount_cents`, la lista de categorías y la regla `from_roommate_id ≠ to_roommate_id` se declaran también como restricciones de la tabla.

## 5. API

### 5.1 Convenciones

- Todas las rutas de la API cuelgan del prefijo `/api/v1`.
- Peticiones y respuestas en JSON, con campos en inglés.
- El dinero viaja siempre como entero de centavos, en campos terminados en `_cents`.
- Las fechas viajan como texto `AAAA-MM-DD`.
- Los valores de `category` son los cinco de la lista cerrada, en español y en minúsculas.
- Los enteros deben llegar como números JSON enteros; no se aceptan como texto ni con decimales.
- Un cuerpo con campos desconocidos se rechaza con 422.

### 5.2 Códigos de estado

| Código | Cuándo |
| --- | --- |
| 200 | Lectura o edición correcta. |
| 201 | Alta correcta. |
| 204 | Eliminación correcta, sin cuerpo. |
| 400 | Los datos superan el esquema pero incumplen una regla de negocio: fecha futura, roomie del cuerpo inexistente, pagarse a sí mismo, rango de fechas invertido. |
| 404 | No existe el recurso indicado en la ruta. |
| 405 | La ruta existe, pero no admite el método usado. |
| 409 | Conflicto con el estado actual: nombre repetido, eliminar un roomie con movimientos. |
| 422 | Los datos no superan el esquema: tipo, formato, longitud, rango, valor fuera de lista, campo obligatorio ausente, lista vacía o con repetidos. |
| 500 | Error no previsto. No expone trazas. |

Si una petición incumple varias cosas a la vez, se responde con un solo error, con esta prioridad: 422, 404, 400, 409. Si coinciden varios incumplimientos de regla de negocio (400), se informa primero de `unknown_roommate`, después de `same_roommate_payment` y al final de `future_date`.

### 5.3 Formato de error

Todas las respuestas de error, incluidas las de validación del esquema, tienen esta forma:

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

- `code`: identificador estable del error, en inglés, del catálogo de la sección 5.4.
- `message`: explicación en español, apta para mostrarse en la interfaz.
- `details`: lista de objetos `{"field", "message"}`. Siempre está presente; es una lista vacía cuando el error no se refiere a campos concretos. `field` es el nombre del campo del cuerpo o del parámetro de consulta.

### 5.4 Catálogo de códigos de error

| Estado | `code` | Significado |
| --- | --- | --- |
| 422 | `validation_error` | Los datos no superan el esquema. `details` lista cada campo inválido. |
| 400 | `future_date` | La fecha es posterior a hoy. |
| 400 | `unknown_roommate` | El cuerpo hace referencia a un roomie que no existe. `details` indica el campo. |
| 400 | `same_roommate_payment` | Quien paga y quien recibe son el mismo roomie. |
| 400 | `invalid_date_range` | La fecha desde es posterior a la fecha hasta. |
| 404 | `roommate_not_found` | No existe el roomie de la ruta. |
| 404 | `expense_not_found` | No existe el gasto de la ruta. |
| 404 | `payment_not_found` | No existe el pago de la ruta. |
| 404 | `not_found` | La ruta no existe. |
| 405 | `method_not_allowed` | La ruta existe, pero no admite el método usado. |
| 409 | `roommate_name_taken` | Ya existe otro roomie con ese nombre. |
| 409 | `roommate_has_movements` | El roomie tiene gastos o pagos y no se puede eliminar. |
| 500 | `internal_error` | Error no previsto. |
| otro | `http_error` | Otro error HTTP generado por el servidor. |

### 5.5 Endpoints

La API tiene exactamente estos 14 endpoints. Todos pueden responder además 500.

| N.º | Método y ruta | Función | Éxito | Errores |
| --- | --- | --- | --- | --- |
| 1 | `GET /api/v1/health` | Estado del servicio. | 200 | — |
| 2 | `GET /api/v1/roommates` | Lista de roomies. | 200 | — |
| 3 | `POST /api/v1/roommates` | Alta de roomie. | 201 | 409, 422 |
| 4 | `PATCH /api/v1/roommates/{id}` | Cambio de nombre. | 200 | 404, 409, 422 |
| 5 | `DELETE /api/v1/roommates/{id}` | Eliminación de roomie. | 204 | 404, 409, 422 |
| 6 | `GET /api/v1/expenses` | Lista de gastos, con filtros. | 200 | 400, 422 |
| 7 | `POST /api/v1/expenses` | Alta de gasto. | 201 | 400, 422 |
| 8 | `PATCH /api/v1/expenses/{id}` | Edición de gasto. | 200 | 400, 404, 422 |
| 9 | `DELETE /api/v1/expenses/{id}` | Eliminación de gasto. | 204 | 404, 422 |
| 10 | `GET /api/v1/payments` | Lista de pagos. | 200 | — |
| 11 | `POST /api/v1/payments` | Alta de pago. | 201 | 400, 422 |
| 12 | `DELETE /api/v1/payments/{id}` | Eliminación de pago. | 204 | 404, 422 |
| 13 | `GET /api/v1/balances` | Saldos y pagos sugeridos. | 200 | — |
| 14 | `GET /api/v1/summary` | Total gastado y total por categoría. | 200 | — |

En las rutas con `{id}`, un identificador que no es un entero se rechaza con 422.

Fuera de la API, el servidor atiende `/` (interfaz), `/static/` (sus archivos), `/docs` (documentación interactiva) y `/openapi.json` (esquema que usa `/docs`).

### 5.6 Cuerpos de petición y respuesta

**Roomies**

Petición de `POST` y de `PATCH`:

```json
{"name": "Ana"}
```

Respuesta de `POST` y `PATCH`, y cada elemento de la lista de `GET`:

```json
{"id": 1, "name": "Ana"}
```

**Gastos**

Petición de `POST`. `date` es opcional; los demás campos son obligatorios:

```json
{
  "description": "Súper de la semana",
  "amount_cents": 100000,
  "date": "2026-12-01",
  "category": "despensa",
  "paid_by_id": 1,
  "participant_ids": [1, 2, 3]
}
```

Petición de `PATCH`: cualquier subconjunto no vacío de esos mismos campos.

Respuesta de `POST` y `PATCH`, y cada elemento de la lista de `GET`. `participant_ids` y `shares` van en orden de identificador ascendente:

```json
{
  "id": 7,
  "description": "Súper de la semana",
  "amount_cents": 100000,
  "date": "2026-12-01",
  "category": "despensa",
  "paid_by_id": 1,
  "participant_ids": [1, 2, 3],
  "shares": [
    {"roommate_id": 1, "share_cents": 33334},
    {"roommate_id": 2, "share_cents": 33333},
    {"roommate_id": 3, "share_cents": 33333}
  ]
}
```

Parámetros de consulta de `GET /api/v1/expenses`, todos opcionales:

| Parámetro | Tipo | Filtra por |
| --- | --- | --- |
| `category` | una de las cinco categorías | Categoría. |
| `paid_by_id` | entero | Quién pagó. |
| `participant_id` | entero | Roomie que participa en el gasto. |
| `date_from` | `AAAA-MM-DD` | Fecha igual o posterior. |
| `date_to` | `AAAA-MM-DD` | Fecha igual o anterior. |

**Pagos**

Petición de `POST`. `date` es opcional:

```json
{"from_roommate_id": 2, "to_roommate_id": 1, "amount_cents": 33333, "date": "2026-12-02"}
```

Respuesta de `POST` y cada elemento de la lista de `GET`:

```json
{"id": 3, "from_roommate_id": 2, "to_roommate_id": 1, "amount_cents": 33333, "date": "2026-12-02"}
```

**Saldos**

Respuesta de `GET /api/v1/balances`:

```json
{
  "balances": [
    {"roommate_id": 1, "name": "Ana", "balance_cents": 5000},
    {"roommate_id": 2, "name": "Beto", "balance_cents": -3000},
    {"roommate_id": 3, "name": "Caro", "balance_cents": -2000}
  ],
  "suggested_payments": [
    {"from_roommate_id": 2, "from_name": "Beto", "to_roommate_id": 1, "to_name": "Ana", "amount_cents": 3000},
    {"from_roommate_id": 3, "from_name": "Caro", "to_roommate_id": 1, "to_name": "Ana", "amount_cents": 2000}
  ]
}
```

**Resumen**

Respuesta de `GET /api/v1/summary`:

```json
{
  "total_cents": 1350000,
  "by_category": [
    {"category": "renta", "total_cents": 1200000},
    {"category": "servicios", "total_cents": 50000},
    {"category": "despensa", "total_cents": 100000},
    {"category": "limpieza", "total_cents": 0},
    {"category": "otros", "total_cents": 0}
  ]
}
```

## 6. Arquitectura

### 6.1 Capas

| Capa | Responsabilidad |
| --- | --- |
| Modelos | Tablas y relaciones con SQLAlchemy. |
| Esquemas | Forma y validación de peticiones y respuestas con Pydantic. De aquí salen los 422. |
| Cálculos | Funciones puras en un módulo propio: reparto, saldos, pagos sugeridos y totales. Reciben y devuelven datos simples, sin base de datos ni reloj. |
| Servicios | Casos de uso y reglas de negocio. Usan los modelos, los cálculos y el reloj. Lanzan excepciones de dominio. |
| API | Rutas de FastAPI: reciben la petición, llaman a un servicio y devuelven el esquema de respuesta. Manejadores globales traducen las excepciones a HTTP. |
| Interfaz | Una sola página con HTML, CSS propio y JavaScript nativo, que consume la API. |

### 6.2 Reglas de dependencia

- La API depende de los servicios y de los esquemas. Las rutas no contienen reglas de negocio.
- Los servicios no dependen de FastAPI: no importan nada de él ni conocen códigos de estado HTTP.
- Los servicios señalan los fallos con excepciones de dominio, agrupadas en tres familias: regla incumplida, recurso inexistente y conflicto.
- Los manejadores globales de la capa de API traducen esas familias a 400, 404 y 409, los errores de validación a 422 y cualquier otra excepción a 500, siempre con el formato de la sección 5.3.
- El módulo de cálculos no depende de ninguna otra capa.
- La interfaz solo conoce la API; no hay HTML generado en el servidor.

### 6.3 Estructura prevista

La estructura se crea en los pasos siguientes; en este paso solo se documenta.

```text
run.py                  Arranque: python run.py [--check] [--no-browser] [--demo]
requirements.txt        Dependencias con versión fija
README.md               Guía de instalación y uso
app/
  main.py               Fábrica create_app()
  config.py             Configuración: ruta de la base de datos, host y puerto
  database.py           Motor, sesiones y creación de tablas
  clock.py              Reloj inyectable
  models.py             Capa de modelos
  schemas.py            Capa de esquemas
  calculations.py       Capa de cálculos (funciones puras)
  errors.py             Excepciones de dominio
  demo_data.py          Datos de demostración
  services/             Capa de servicios, un módulo por recurso
  api/                  Capa de API: rutas, dependencias y manejadores de error
  static/               Capa de interfaz: index.html, styles.css, app.js y favicon.svg
data/                   Archivo SQLite, creado al arrancar
tests/                  Vacía en esta actividad
docs/                   PRD y bitácora
```

### 6.4 Puntos de apoyo para las pruebas

- **Fábrica `create_app()`**: construye la aplicación a partir de su configuración, de modo que una prueba puede crear una instancia propia con otra base de datos.
- **Sesión de base de datos inyectable**: las rutas reciben la sesión como dependencia de FastAPI, sustituible en las pruebas.
- **Reloj inyectable**: «hoy» nunca se obtiene directamente del sistema dentro de un servicio; llega como dependencia, sustituible por una fecha fija.
- **Funciones puras**: el reparto, los saldos y los pagos sugeridos se pueden probar sin servidor ni base de datos.
- **Atributos `data-testid`**: en kebab-case y en inglés, en cada control, lista, fila y mensaje de la interfaz. Las filas incluyen el identificador del registro, por ejemplo `expense-row-7`.

### 6.5 Arranque

- `python run.py` es el único comando de arranque. Prepara el entorno (CA-18.6), arranca el servidor como proceso hijo con el Python de `.venv`, espera a que el endpoint de salud responda, muestra la dirección (por defecto `http://127.0.0.1:8000`) y abre el navegador (CA-18.7). La aplicación crea la base de datos si no existe. El servidor se detiene con Ctrl+C.
- `python run.py --check` comprueba que la aplicación arranca y responde, y termina (CA-18.8).
- `python run.py --no-browser` arranca sin abrir el navegador (CA-18.9).
- `python run.py --demo` hace lo mismo que el arranque normal y antes carga los datos de demostración si la base de datos está vacía (RF-18).
- `run.py` está escrito para Windows, macOS y Linux, y muestra todos sus mensajes en español con la consola en UTF-8. En macOS y Linux el comando habitual es `python3 run.py`. Solo se ha verificado por ejecución en Windows.

## 7. Supuestos

Decisiones tomadas por el asistente en puntos que el responsable del producto no fijó. Quedan aprobadas mientras no contradigan sus decisiones.

1. En el nombre de un roomie, «espacios sobrantes» incluye los grupos de espacios interiores, que se reducen a uno (CA-01.1). En el concepto de un gasto solo se recortan los extremos (CA-05.1).
2. La comparación de nombres sin distinguir mayúsculas se hace sobre el texto normalizado en Unicode, para que una misma letra acentuada escrita de dos formas técnicas distintas cuente como la misma (sección 4.2).
3. Los empates de fecha en los listados se ordenan por identificador descendente (CA-07.2, CA-13.1).
4. Los roomies y los saldos se listan por identificador ascendente (CA-02.1, CA-10.4).
5. Filtrar gastos por un roomie inexistente devuelve una lista vacía, no un error (CA-07.8).
6. Un rango de fechas invertido en los filtros se rechaza con 400 (CA-07.7).
7. Una lista de participantes vacía o con repetidos es un error de esquema, 422 (CA-05.8).
8. Un roomie inexistente citado en el cuerpo de una petición da 400; solo el recurso de la ruta da 404 (sección 5.2).
9. La edición de un gasto es parcial y exige al menos un campo (CA-08.2, CA-08.5).
10. Los cuerpos con campos desconocidos y los enteros enviados como texto o con decimales se rechazan con 422 (sección 5.1).
11. Ante varios incumplimientos simultáneos se informa de uno solo, con prioridad 422, 404, 400, 409 (sección 5.2).
12. `details` está siempre presente, aunque sea como lista vacía (sección 5.3).
13. Las rutas inexistentes responden 404 con el formato único y el código `not_found` (sección 5.4).
14. La respuesta de un gasto incluye sus partes calculadas, y la de saldos incluye los nombres, para que la interfaz no tenga que recalcular nada (sección 5.6).
15. Los valores de `category` en la API son las cinco palabras en español, tal como las fijó el responsable del producto, aunque el resto de identificadores esté en inglés (sección 5.1).
16. Los identificadores no se reutilizan tras una eliminación (sección 4.2).
17. El servidor escucha en `127.0.0.1:8000` (RNF-01).
18. Las dependencias se instalan en un entorno virtual `.venv` dentro de la carpeta del proyecto (RNF-04).
19. El archivo SQLite se guarda en `data/` (sección 6.3).
20. Los datos de demostración solo se cargan sobre una base de datos vacía (CA-18.4).
21. La interfaz recibe los montos en pesos y los convierte a centavos (CA-16.5).
22. Las eliminaciones se confirman dentro de la página, sin diálogos nativos, para que las pruebas de interfaz sean sencillas (CA-16.8).
23. El botón de un pago sugerido lo registra con la fecha de hoy (CA-11.9).
24. La interfaz se organiza en cinco secciones dentro de la misma página y sus archivos se sirven en `/static/` (CA-16.1, sección 5.5).
25. Requisitos de usabilidad y navegadores: 360 px de ancho mínimo, uso con teclado, Chromium y Firefox actuales (RNF-10, RNF-12).
26. La estructura de archivos de la sección 6.3 es la prevista; si algún paso posterior necesita ajustarla, se actualizará este documento.
