

# Banco de Pruebas Fotovoltaico - Proyecto
Debe descargar el comprimido y extraerlo para ver los archivos de configuracion para el iGate.


#Proyecto
# Detalle del proyecto
El proyecto consiste en el diseño e implementación de un banco de pruebas electrónico para la caracterización eléctrica y térmica de paneles fotovoltaicos. El sistema utiliza una Raspberry Pi 4B como unidad principal de procesamiento, encargada de adquirir los datos de los sensores, controlar la iluminación halógena y mostrar los resultados mediante una interfaz gráfica desarrollada en Python. El banco permite realizar mediciones de voltaje de circuito abierto (Voc), corriente de cortocircuito (Isc) y comportamiento del panel bajo carga. Además, recopila información de irradiancia y temperatura, y permite visualizar imágenes térmicas para identificar posibles puntos calientes en la superficie del panel.
<img width="1600" height="1200" alt="Banco" src="https://github.com/user-attachments/assets/e8485479-3f54-45cc-a986-fbc6663a0904" />

# Implementacion
- Hardware
El sistema está compuesto por una Raspberry Pi 4B, sensores electrónicos y módulos de adquisición de datos. Entre los principales componentes se encuentran el sensor INA219 para la medición de variables eléctricas, el Spektron 210 junto con el convertidor ADS1115 para la medición de irradiancia, el sensor PT1000 con el módulo MAX31865 para la medición de temperatura y la cámara térmica MLX90640 para obtener imágenes de la superficie del panel. La iluminación se implementa mediante 12 bombillos halógenos H4 de 12 V, controlados individualmente o en conjunto mediante módulos de expansión MCP23017 y circuitos de manejo de relés.
- Software
El software está desarrollado en Python y utiliza Tkinter para la interfaz gráfica y Matplotlib para la representación de los datos. La aplicación permite seleccionar el tipo de medición, iniciar y detener las pruebas, visualizar las variables adquiridas, controlar los bombillos halógenos y guardar los registros en archivos CSV.
Las gráficas se adaptan al tipo de medición seleccionado: Isc frente al tiempo y temperatura frente al tiempo; Voc frente al tiempo y temperatura frente al tiempo; o las curvas I-V y P-V para las pruebas con carga.
<img width="1242" height="759" alt="diagrama3 (1)" src="https://github.com/user-attachments/assets/ec1617b5-47fe-4164-8295-4536b159d2c3" />

# Sistema de adquisición y control
La Raspberry Pi 4B centraliza la comunicación con los sensores mediante los protocolos I2C y SPI. Los datos adquiridos se procesan y presentan en la interfaz gráfica, permitiendo observar el comportamiento eléctrico y térmico del panel durante las pruebas.

El sistema de control de iluminación permite modificar el estado de los filamentos de los bombillos halógenos, utilizando los modos de alta, baja y apagado. También se dispone de un control matricial para seleccionar individualmente cada bombillo.

<img width="1170" height="745" alt="GUI" src="https://github.com/user-attachments/assets/d931391b-6f11-4942-9758-d645bdb43fb6" />

# Caracterización de paneles fotovoltaicos
El banco permite recopilar información para evaluar el comportamiento de los paneles fotovoltaicos bajo condiciones controladas de iluminación. Mediante las mediciones eléctricas, la irradiancia y la temperatura, es posible analizar su respuesta durante las pruebas.
<img width="1173" height="740" alt="IscExperimental" src="https://github.com/user-attachments/assets/0692c24e-a522-4c02-9c03-683d89583bab" />
Adicionalmente, la cámara térmica MLX90640 permite capturar imágenes de la superficie del panel para observar la distribución de temperatura e identificar posibles puntos calientes. Los datos obtenidos pueden almacenarse en archivos CSV para su posterior análisis.
<img width="1175" height="739" alt="TermicaMLX" src="https://github.com/user-attachments/assets/d19b5ef1-31ac-40f4-a3d5-b8492da0d638" />
