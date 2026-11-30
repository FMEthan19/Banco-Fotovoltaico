"""
====================================================================
LECTURA DE IRRADIANCIA (SIN FILTRO EXPONENCIAL - 100 MUESTRAS)
--------------------------------------------------------------------
Sensor: Spektron 210
ADC: ADS1115

Método:
- Lectura single-ended de A0 y A1
- Cálculo diferencial manual: V = A0 - A1
- Promedio de 100 muestras
- Conversión a irradiancia

====================================================================
"""

import platform
import random
import time

# ==========================================================
# DETECCIÓN DE ENTORNO
# ==========================================================

if platform.system() == "Linux":
    MODO_HARDWARE = True
else:
    MODO_HARDWARE = False

# ==========================================================
# CONSTANTES SENSOR
# ==========================================================

VOLTAJE_REFERENCIA = 0.0803   # 80.3 mV
IRRADIANCIA_REFERENCIA = 1000

FACTOR_CALIBRACION = IRRADIANCIA_REFERENCIA / VOLTAJE_REFERENCIA

# Configuración ADC
GAIN = 16
NUM_MUESTRAS = 100

# ==========================================================
# INICIALIZACIÓN ADS1115
# ==========================================================

if MODO_HARDWARE:
    try:
        import Adafruit_ADS1x15

        adc = Adafruit_ADS1x15.ADS1115(address=0x48, busnum=1)

        print("ADS1115 inicializado (modo A0-A1 separado)")

    except Exception as e:
        print("Error ADS1115:", e)
        MODO_HARDWARE = False


# ==========================================================
# FUNCIÓN PRINCIPAL
# ==========================================================

def leer_irradiancia():
    """
    Retorna:
    voltaje diferencial (V)
    irradiancia (W/m²)
    """

    if MODO_HARDWARE:
        try:
            suma = 0

            for _ in range(NUM_MUESTRAS):

                # Lectura individual
                raw_a0 = adc.read_adc(0, gain=GAIN)
                raw_a1 = adc.read_adc(1, gain=GAIN)

                # Conversión a voltaje
                v_a0 = raw_a0 * (0.256 / 32767)
                v_a1 = raw_a1 * (0.256 / 32767)

                # Diferencial manual
                v_diff = v_a0 - v_a1

                suma += v_diff

                # Tiempo optimizado
                time.sleep(0.001)

            # Promedio
            voltaje = suma / NUM_MUESTRAS

            # Valor absoluto (por inversión de cables)
            voltaje = abs(voltaje)

            # Filtro de ruido bajo
            if voltaje < 0.0005:
                voltaje = 0

            # Conversión a irradiancia
            irradiancia = voltaje * FACTOR_CALIBRACION

            print(
                f"A0-A1: {voltaje*1000:.3f} mV | "
                f"Irradiancia: {irradiancia:.2f} W/m²"
            )

        except Exception as e:
            print("Error lectura:", e)
            voltaje = 0.0
            irradiancia = 0.0

    else:
        # ==================================================
        # SIMULACIÓN WINDOWS
        # ==================================================

        irradiancia = random.uniform(200, 1000)
        voltaje = irradiancia / FACTOR_CALIBRACION

    return voltaje, irradiancia
