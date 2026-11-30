# # Banco de Pruebas Fotovoltaico - Proyecto
Debe descargar el comprimido y extraerlo para ver los archivos de configuracion para el iGate.


#Proyecto
# Detalle del proyecto
El proyecto consiste en el diseño e implementación de un banco de pruebas electrónico para la caracterización eléctrica y térmica de paneles fotovoltaicos. El sistema utiliza una Raspberry Pi 4B como unidad principal de procesamiento, encargada de adquirir los datos de los sensores, controlar la iluminación halógena y mostrar los resultados mediante una interfaz gráfica desarrollada en Python. El banco permite realizar mediciones de voltaje de circuito abierto (Voc), corriente de cortocircuito (Isc) y comportamiento del panel bajo carga. Además, recopila información de irradiancia y temperatura, y permite visualizar imágenes térmicas para identificar posibles puntos calientes en la superficie del panel.

# Implementacion
- Hardware
El sistema está compuesto por una Raspberry Pi 4B, sensores electrónicos y módulos de adquisición de datos. Entre los principales componentes se encuentran el sensor INA219 para la medición de variables eléctricas, el Spektron 210 junto con el convertidor ADS1115 para la medición de irradiancia, el sensor PT1000 con el módulo MAX31865 para la medición de temperatura y la cámara térmica MLX90640 para obtener imágenes de la superficie del panel. La iluminación se implementa mediante 12 bombillos halógenos H4 de 12 V, controlados individualmente o en conjunto mediante módulos de expansión MCP23017 y circuitos de manejo de relés.
- Software
El software está desarrollado en Python y utiliza Tkinter para la interfaz gráfica y Matplotlib para la representación de los datos. La aplicación permite seleccionar el tipo de medición, iniciar y detener las pruebas, visualizar las variables adquiridas, controlar los bombillos halógenos y guardar los registros en archivos CSV.
Las gráficas se adaptan al tipo de medición seleccionado: Isc frente al tiempo y temperatura frente al tiempo; Voc frente al tiempo y temperatura frente al tiempo; o las curvas I-V y P-V para las pruebas con carga.

# Sistema de adquisición y control
La Raspberry Pi 4B centraliza la comunicación con los sensores mediante los protocolos I2C y SPI. Los datos adquiridos se procesan y presentan en la interfaz gráfica, permitiendo observar el comportamiento eléctrico y térmico del panel durante las pruebas.

El sistema de control de iluminación permite modificar el estado de los filamentos de los bombillos halógenos, utilizando los modos de alta, baja y apagado. También se dispone de un control matricial para seleccionar individualmente cada bombillo.

# Caracterización de paneles fotovoltaicos
El banco permite recopilar información para evaluar el comportamiento de los paneles fotovoltaicos bajo condiciones controladas de iluminación. Mediante las mediciones eléctricas, la irradiancia y la temperatura, es posible analizar su respuesta durante las pruebas.

Adicionalmente, la cámara térmica MLX90640 permite capturar imágenes de la superficie del panel para observar la distribución de temperatura e identificar posibles puntos calientes. Los datos obtenidos pueden almacenarse en archivos CSV para su posterior análisis.
