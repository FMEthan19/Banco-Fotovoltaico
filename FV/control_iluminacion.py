"""
CONTROL DE ILUMINACION HALOGENA - BANCO FOTOVOLTAICO

Raspberry Pi 4B:
  MCP23017 R16: 0x27
  MCP23017 R8 : 0x21

Logica:
  Estado 0 = apagado
  Estado 1 = baja  (cable rojo)
  Estado 2 = alta  (cable negro)

Los MCP manejan las entradas de los ULN2803A.
Con la conexion prevista, HIGH en el MCP activa la entrada
correspondiente del ULN2803A y este lleva IN del modulo de
reles a nivel bajo.

IMPORTANTE:
  - Alimentar los MCP a 3.3 V si comparten I2C directamente
    con la Raspberry Pi.
  - GND comun solo despues de verificar la seguridad electrica.
  - Probar primero sin alimentar los filamentos halogenos.
"""

import platform
import threading

HARDWARE = platform.system() == "Linux"

BUS_NUM = 1
ADDR_R16 = 0x27
ADDR_R8 = 0x21

# Registros MCP23017 con BANK=0 (configuracion por defecto)
IODIRA = 0x00
IODIRB = 0x01
OLATA = 0x14
OLATB = 0x15

estado_bombillos = [0] * 12
_bus = None
_inicializado = False
_lock = threading.RLock()

# Mapeo: (direccion MCP, puerto, bit BAJA-rojo, bit ALTA-negro)
# R16: H1-H4 en GPA y H5-H8 en GPB.
# R8 : H9-H12 en GPA; GPB queda como entrada.
MAPEO = [
    (ADDR_R16, "A", 7, 6),  # H1
    (ADDR_R16, "A", 5, 4),  # H2
    (ADDR_R16, "A", 3, 2),  # H3
    (ADDR_R16, "A", 1, 0),  # H4
    (ADDR_R16, "B", 7, 6),  # H5
    (ADDR_R16, "B", 5, 4),  # H6
    (ADDR_R16, "B", 3, 2),  # H7
    (ADDR_R16, "B", 1, 0),  # H8
    (ADDR_R8,  "A", 7, 6),  # H9
    (ADDR_R8,  "A", 5, 4),  # H10
    (ADDR_R8,  "A", 3, 2),  # H11
    (ADDR_R8,  "A", 1, 0),  # H12
]


def _obtener_bus():
    global _bus
    if _bus is None:
        try:
            from smbus2 import SMBus
        except ImportError as exc:
            raise RuntimeError(
                "No se encuentra smbus2. Instala con: "
                "sudo apt install python3-smbus i2c-tools "
                "o pip install smbus2"
            ) from exc
        _bus = SMBus(BUS_NUM)
    return _bus


def _escribir_puerto(direccion, puerto, valor):
    registro = OLATA if puerto == "A" else OLATB
    _obtener_bus().write_byte_data(direccion, registro, valor & 0xFF)


def _leer_puerto(direccion, puerto):
    registro = OLATA if puerto == "A" else OLATB
    return _obtener_bus().read_byte_data(direccion, registro)


def inicializar():
    """Inicializa los MCP. Debe llamarse una vez al iniciar la GUI."""
    global _inicializado, estado_bombillos

    if not HARDWARE:
        _inicializado = True
        print("Modo simulacion: control de iluminacion")
        return True

    with _lock:
        bus = _obtener_bus()
        try:
            # Colocar primero los latches en LOW para evitar pulsos
            # al cambiar posteriormente los pines a salida.
            bus.write_byte_data(ADDR_R16, OLATA, 0x00)
            bus.write_byte_data(ADDR_R16, OLATB, 0x00)
            bus.write_byte_data(ADDR_R8, OLATA, 0x00)
            bus.write_byte_data(ADDR_R8, OLATB, 0x00)

            # R16: ambos puertos como salidas.
            bus.write_byte_data(ADDR_R16, IODIRA, 0x00)
            bus.write_byte_data(ADDR_R16, IODIRB, 0x00)

            # R8: GPA salidas (H9-H12); GPB entradas (no utilizado).
            bus.write_byte_data(ADDR_R8, IODIRA, 0x00)
            bus.write_byte_data(ADDR_R8, IODIRB, 0xFF)

            # Verificar que los registros de direccion quedaron escritos.
            comprobaciones = [
                (ADDR_R16, IODIRA, 0x00),
                (ADDR_R16, IODIRB, 0x00),
                (ADDR_R8, IODIRA, 0x00),
                (ADDR_R8, IODIRB, 0xFF),
            ]
            for direccion, registro, esperado in comprobaciones:
                obtenido = bus.read_byte_data(direccion, registro)
                if obtenido != esperado:
                    raise RuntimeError(
                        f"Error MCP 0x{direccion:02X}, registro "
                        f"0x{registro:02X}: esperado 0x{esperado:02X}, "
                        f"leido 0x{obtenido:02X}"
                    )

            _inicializado = True
            estado_bombillos = [0] * 12
            print("MCP23017 inicializados: R16=0x27, R8=0x21")
            return True

        except Exception:
            _inicializado = False
            raise


def _exigir_inicializacion():
    if HARDWARE and not _inicializado:
        raise RuntimeError(
            "Los MCP23017 no estan inicializados. "
            "Ejecuta luces.inicializar() al iniciar la aplicacion."
        )


def _valores_puertos(estados):
    """Calcula los valores OLAT para los cuatro puertos usados."""
    valores = {
        (ADDR_R16, "A"): 0x00,
        (ADDR_R16, "B"): 0x00,
        (ADDR_R8, "A"): 0x00,
    }

    for indice, estado in enumerate(estados):
        direccion, puerto, bit_baja, bit_alta = MAPEO[indice]
        if estado == 1:
            valores[(direccion, puerto)] |= (1 << bit_baja)
        elif estado == 2:
            valores[(direccion, puerto)] |= (1 << bit_alta)

    return valores


def _aplicar_estados(estados):
    global estado_bombillos
    _exigir_inicializacion()

    if len(estados) != 12 or any(e not in (0, 1, 2) for e in estados):
        raise ValueError("Se requieren 12 estados validos: 0, 1 o 2.")

    with _lock:
        if HARDWARE:
            valores = _valores_puertos(estados)

            # Primero apagar todas las salidas usadas. Esto evita que
            # los dos filamentos de un mismo bombillo queden activos
            # simultaneamente durante un cambio de estado.
            _escribir_puerto(ADDR_R16, "A", 0x00)
            _escribir_puerto(ADDR_R16, "B", 0x00)
            _escribir_puerto(ADDR_R8, "A", 0x00)

            # Aplicar el nuevo estado solicitado.
            _escribir_puerto(ADDR_R16, "A", valores[(ADDR_R16, "A")])
            _escribir_puerto(ADDR_R16, "B", valores[(ADDR_R16, "B")])
            _escribir_puerto(ADDR_R8, "A", valores[(ADDR_R8, "A")])

        estado_bombillos = list(estados)


def encender_altas():
    _aplicar_estados([2] * 12)
    print("Todos los bombillos en ALTA")


def encender_bajas():
    _aplicar_estados([1] * 12)
    print("Todos los bombillos en BAJA")


def apagar():
    _aplicar_estados([0] * 12)
    print("Todos los bombillos APAGADOS")


def control_halogenos(indice, estado):
    if not isinstance(indice, int) or not 0 <= indice < 12:
        raise IndexError("El indice del bombillo debe estar entre 0 y 11.")
    if estado not in (0, 1, 2):
        raise ValueError("El estado debe ser 0=apagado, 1=baja o 2=alta.")

    nuevos = obtener_estado()
    nuevos[indice] = estado
    _aplicar_estados(nuevos)

    nombres = {0: "APAGADO", 1: "BAJA", 2: "ALTA"}
    print(f"Bombillo {indice + 1} -> {nombres[estado]}")


def obtener_estado():
    return estado_bombillos.copy()


def limpiar_gpio():
    """Apaga salidas y cierra el bus I2C al cerrar la aplicacion."""
    global _bus, _inicializado

    with _lock:
        if HARDWARE and _bus is not None:
            try:
                if _inicializado:
                    _bus.write_byte_data(ADDR_R16, OLATA, 0x00)
                    _bus.write_byte_data(ADDR_R16, OLATB, 0x00)
                    _bus.write_byte_data(ADDR_R8, OLATA, 0x00)
            finally:
                _bus.close()
                _bus = None
        _inicializado = False
