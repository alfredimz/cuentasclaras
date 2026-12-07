"""Arranque de CuentasClaras con un solo comando: ``python run.py``.

Comprueba la versión de Python, prepara el entorno virtual ``.venv``, instala
las dependencias si hace falta, arranca el servidor local y abre el navegador.

Este archivo solo usa la biblioteca estándar, porque debe poder ejecutarse
antes de que exista ``.venv``, y solo usa sintaxis válida desde Python 3.6,
para que una versión antigua muestre el aviso de versión insuficiente en lugar
de un error de sintaxis.
"""

import hashlib
import json
import os
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
import webbrowser

MIN_PYTHON = (3, 11)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
VENV_DIR = os.path.join(BASE_DIR, ".venv")
REQUIREMENTS_FILE = os.path.join(BASE_DIR, "requirements.txt")
FINGERPRINT_FILE = os.path.join(VENV_DIR, "cuentasclaras-requirements.sha256")

APP_FACTORY = "app.main:create_app"
DEMO_MODULE = "app.demo_data"
HEALTH_PATH = "/api/v1/health"
EXPECTED_HEALTH_BODY = {"status": "ok"}
# Página que se abre en el navegador al arrancar: la interfaz.
BROWSER_PATH = "/"

STARTUP_TIMEOUT_SECONDS = 30
SHUTDOWN_TIMEOUT_SECONDS = 10

CHECK_PASSED_MESSAGE = "Comprobación superada"

HELP_TEXT = """Uso: python run.py [opciones]

Arranca CuentasClaras: prepara el entorno virtual .venv, instala las
dependencias si hace falta, inicia el servidor local y abre el navegador.

Opciones:
  -h, --help     Muestra esta ayuda y termina.
  --check        Arranca el servidor, consulta el endpoint de salud, informa
                 del resultado y se detiene, sin abrir el navegador.
  --no-browser   Arranca el servidor sin abrir el navegador.
  --demo         Antes de arrancar, carga datos de demostración (tres roomies,
                 seis gastos y un pago) si la base de datos está vacía. Si ya
                 contiene datos, avisa y no modifica nada.

Las opciones se pueden combinar, por ejemplo: python run.py --demo --check

Para detener el servidor, pulsa Ctrl+C."""


class LauncherError(Exception):
    """Fallo que impide arrancar.

    ``message`` es una sola línea que explica qué falló; ``detail`` es la
    salida de la herramienta que falló, si la hay.
    """

    def __init__(self, message, detail=""):
        Exception.__init__(self, message)
        self.message = message
        self.detail = detail


class UsageError(Exception):
    """Las opciones de la línea de comandos no son válidas."""


def configure_console():
    """Hace que la consola escriba en UTF-8, para acentos y eñes."""
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is None:
            continue
        try:
            reconfigure(encoding="utf-8", errors="replace")
        except (ValueError, OSError):
            continue


def say(text=""):
    print(text, flush=True)


def parse_options(arguments):
    """Interpreta las opciones y devuelve un diccionario con ellas."""
    options = {"help": False, "check": False, "no_browser": False, "demo": False}
    for argument in arguments:
        if argument in ("-h", "--help"):
            options["help"] = True
        elif argument == "--check":
            options["check"] = True
        elif argument == "--no-browser":
            options["no_browser"] = True
        elif argument == "--demo":
            options["demo"] = True
        else:
            raise UsageError(
                "opción desconocida «{}». Consulta las opciones con: "
                "python run.py --help".format(argument)
            )
    return options


def format_version(version_info):
    return ".".join(str(part) for part in tuple(version_info)[:3])


def check_python_version(version_info=None):
    """Exige la versión mínima de Python que fija el PRD."""
    current = tuple(sys.version_info if version_info is None else version_info)
    if current[:2] < MIN_PYTHON:
        raise LauncherError(
            "se necesita Python {} o superior y este es Python {}. Instala una "
            "versión más reciente desde https://www.python.org/downloads/ y "
            "vuelve a ejecutar este comando con ella.".format(
                format_version(MIN_PYTHON), format_version(current)
            )
        )
    return format_version(current)


def venv_python_path():
    if os.name == "nt":
        return os.path.join(VENV_DIR, "Scripts", "python.exe")
    return os.path.join(VENV_DIR, "bin", "python")


def child_environment():
    """Entorno de los procesos hijos, con la salida en UTF-8."""
    environment = dict(os.environ)
    environment["PYTHONIOENCODING"] = "utf-8"
    environment["PYTHONUTF8"] = "1"
    return environment


def run_captured(command):
    """Ejecuta un comando y devuelve su código de salida y su salida."""
    try:
        result = subprocess.run(
            command,
            cwd=BASE_DIR,
            env=child_environment(),
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            universal_newlines=True,
            encoding="utf-8",
            errors="replace",
        )
    except OSError as error:
        return 1, str(error)
    return result.returncode, result.stdout.strip()


def venv_is_usable():
    """Indica si ``.venv`` tiene un Python válido y con pip."""
    python_path = venv_python_path()
    if not os.path.isfile(python_path):
        return False
    exit_code, output = run_captured(
        [python_path, "-c", "import sys, pip; print('%d.%d' % sys.version_info[:2])"]
    )
    if exit_code != 0:
        return False
    try:
        major, minor = output.splitlines()[-1].split(".")
        return (int(major), int(minor)) >= MIN_PYTHON
    except (IndexError, ValueError):
        return False


def create_venv(clear):
    command = [sys.executable, "-m", "venv"]
    if clear:
        command.append("--clear")
    command.append(VENV_DIR)
    exit_code, output = run_captured(command)
    if exit_code != 0 or not os.path.isfile(venv_python_path()):
        raise LauncherError(
            "no se pudo crear el entorno virtual .venv. En Debian y Ubuntu "
            "hace falta instalar antes el paquete python3-venv.",
            output,
        )


def ensure_venv():
    """Crea ``.venv`` si falta y lo recrea si está dañado."""
    if not os.path.exists(VENV_DIR):
        say("Entorno virtual: no existe; creando .venv…")
        create_venv(clear=False)
        say("Entorno virtual: creado.")
    elif venv_is_usable():
        say("Entorno virtual: listo.")
    else:
        say("Aviso: el entorno virtual .venv está dañado o incompleto; se recrea.")
        create_venv(clear=True)
        say("Entorno virtual: recreado.")


def requirements_fingerprint():
    try:
        with open(REQUIREMENTS_FILE, "rb") as requirements:
            return hashlib.sha256(requirements.read()).hexdigest()
    except OSError:
        raise LauncherError(
            "no se encontró el archivo requirements.txt en la carpeta del proyecto."
        )


def stored_fingerprint():
    try:
        with open(FINGERPRINT_FILE, "r", encoding="utf-8") as fingerprint:
            return fingerprint.read().strip()
    except OSError:
        return ""


def ensure_dependencies():
    """Instala las dependencias solo si faltan o si cambió requirements.txt."""
    current = requirements_fingerprint()
    if stored_fingerprint() == current:
        say("Dependencias: ya instaladas; no se reinstalan.")
        return

    say("Dependencias: instalando desde requirements.txt (puede tardar unos minutos)…")
    if os.path.exists(FINGERPRINT_FILE):
        os.remove(FINGERPRINT_FILE)
    exit_code, output = run_captured(
        [
            venv_python_path(),
            "-m",
            "pip",
            "install",
            "--disable-pip-version-check",
            "--quiet",
            "-r",
            REQUIREMENTS_FILE,
        ]
    )
    if exit_code != 0:
        raise LauncherError(
            "no se pudieron instalar las dependencias. Revisa la conexión a "
            "internet y el detalle de pip que aparece arriba.",
            output,
        )
    with open(FINGERPRINT_FILE, "w", encoding="utf-8") as fingerprint:
        fingerprint.write(current + "\n")
    say("Dependencias: instaladas.")


def load_app_settings():
    """Lee la configuración de la aplicación: host, puerto y base de datos."""
    if BASE_DIR not in sys.path:
        sys.path.insert(0, BASE_DIR)
    from app.config import ConfigError, load_settings

    try:
        return load_settings()
    except ConfigError as error:
        raise LauncherError("la configuración no es válida. {}".format(error))


def local_host(host):
    """Dirección a la que conectarse desde este equipo para llegar al servidor."""
    if host in ("", "0.0.0.0"):
        return "127.0.0.1"
    if host == "::":
        return "::1"
    return host


def base_url(host, port):
    address = local_host(host)
    if ":" in address:
        address = "[{}]".format(address)
    return "http://{}:{}".format(address, port)


def port_is_in_use(host, port):
    """Indica si ya hay un servidor escuchando en esa dirección y puerto."""
    try:
        connection = socket.create_connection((local_host(host), port), timeout=1)
    except OSError:
        return False
    connection.close()
    return True


def ensure_port_is_free(host, port):
    if port_is_in_use(host, port):
        raise LauncherError(
            "el puerto {} ya está en uso. Cierra el programa que lo ocupa o "
            "elige otro puerto con la variable CUENTASCLARAS_PORT.".format(port)
        )
    say("Puerto {}: libre.".format(port))


def load_demo_data():
    """Carga los datos de demostración con el Python de ``.venv``.

    El módulo decide si la base está vacía y escribe él mismo el resultado en
    la consola; si la base ya tiene datos, avisa y termina sin error.
    """
    try:
        result = subprocess.run(
            [venv_python_path(), "-m", DEMO_MODULE],
            cwd=BASE_DIR,
            env=child_environment(),
            stdin=subprocess.DEVNULL,
        )
    except OSError as error:
        raise LauncherError(
            "no se pudieron cargar los datos de demostración. {}".format(error)
        )
    if result.returncode != 0:
        raise LauncherError(
            "no se pudieron cargar los datos de demostración. Revisa el mensaje "
            "que aparece arriba."
        )


def start_server(host, port):
    command = [
        venv_python_path(),
        "-m",
        "uvicorn",
        APP_FACTORY,
        "--factory",
        "--host",
        host,
        "--port",
        str(port),
    ]
    try:
        return subprocess.Popen(
            command,
            cwd=BASE_DIR,
            env=child_environment(),
            stdin=subprocess.DEVNULL,
        )
    except OSError as error:
        raise LauncherError("no se pudo arrancar el servidor. {}".format(error))


def stop_server(process):
    """Detiene el servidor y espera a que termine."""
    if process.poll() is not None:
        return
    if os.name == "nt":
        # En Windows el Python de .venv lanza el intérprete real como proceso
        # hijo, así que hay que cerrar el árbol completo.
        try:
            subprocess.run(
                ["taskkill", "/PID", str(process.pid), "/T", "/F"],
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        except OSError:
            process.terminate()
    else:
        process.terminate()
    try:
        process.wait(timeout=SHUTDOWN_TIMEOUT_SECONDS)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait()


def wait_for_health(process, url):
    """Espera a que el endpoint de salud responda lo que define el PRD."""
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    deadline = time.monotonic() + STARTUP_TIMEOUT_SECONDS
    while time.monotonic() < deadline:
        exit_code = process.poll()
        if exit_code is not None:
            raise LauncherError(
                "el servidor se detuvo al arrancar, con código de salida {}. "
                "Revisa los mensajes que aparecen arriba.".format(exit_code)
            )
        try:
            response = opener.open(url, timeout=2)
            try:
                status = response.getcode()
                body = response.read().decode("utf-8", "replace")
            finally:
                response.close()
        except urllib.error.HTTPError as error:
            raise LauncherError(
                "el endpoint de salud respondió con el estado {} en lugar de "
                "200.".format(error.code)
            )
        except (urllib.error.URLError, OSError):
            time.sleep(0.25)
            continue

        try:
            parsed_body = json.loads(body)
        except ValueError:
            parsed_body = None
        if status != 200 or parsed_body != EXPECTED_HEALTH_BODY:
            raise LauncherError(
                "el endpoint de salud respondió {} con un cuerpo inesperado: "
                "{}".format(status, body)
            )
        return status, body
    raise LauncherError(
        "el servidor no respondió en el endpoint de salud tras {} "
        "segundos.".format(STARTUP_TIMEOUT_SECONDS)
    )


def open_browser(url):
    say("Navegador: abriendo {}".format(url))
    try:
        opened = webbrowser.open(url)
    except Exception:
        opened = False
    if not opened:
        say("Aviso: no se pudo abrir el navegador. Abre esa dirección a mano.")


def serve_until_stopped(process):
    """Mantiene el servidor en marcha hasta que se pulse Ctrl+C o termine solo."""
    try:
        exit_code = process.wait()
    except KeyboardInterrupt:
        # Ctrl+C llega también al servidor, que se cierra por sí mismo.
        try:
            process.wait(timeout=SHUTDOWN_TIMEOUT_SECONDS)
        except (KeyboardInterrupt, subprocess.TimeoutExpired):
            pass
        stop_server(process)
        say("Servidor: detenido.")
        return
    raise LauncherError(
        "el servidor se detuvo de forma inesperada, con código de salida "
        "{}.".format(exit_code)
    )


def launch(options):
    say("CuentasClaras: preparando el arranque…")
    say("Python {}: correcto.".format(check_python_version()))
    ensure_venv()
    ensure_dependencies()
    settings = load_app_settings()
    host, port = settings.host, settings.port
    say("Base de datos: {}".format(settings.database_path))
    ensure_port_is_free(host, port)
    if options["demo"]:
        load_demo_data()

    url = base_url(host, port)
    health_url = url + HEALTH_PATH
    say("Servidor: arrancando en {}…".format(url))
    process = start_server(host, port)
    try:
        status, body = wait_for_health(process, health_url)
        say("Endpoint de salud: GET {} respondió {} {}".format(health_url, status, body))
        if options["check"]:
            return
        say("CuentasClaras está en marcha en {}".format(url))
        if not options["no_browser"]:
            open_browser(url + BROWSER_PATH)
        say("Para detener el servidor, pulsa Ctrl+C.")
        serve_until_stopped(process)
    finally:
        if process.poll() is None:
            stop_server(process)
            say("Servidor: detenido.")


def main(arguments):
    configure_console()
    check_mode = "--check" in arguments
    failure_prefix = "Comprobación fallida: " if check_mode else "Error: "

    try:
        options = parse_options(arguments)
    except UsageError as error:
        say(failure_prefix + str(error))
        return 1

    if options["help"]:
        say(HELP_TEXT)
        return 0

    try:
        launch(options)
    except LauncherError as error:
        if error.detail:
            say(error.detail)
        say(failure_prefix + error.message)
        return 1
    except KeyboardInterrupt:
        say(failure_prefix + "arranque cancelado con Ctrl+C.")
        return 1

    if check_mode:
        say(CHECK_PASSED_MESSAGE)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
