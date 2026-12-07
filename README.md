# 🎛️ Mesa Musical Interactiva (Interactive Music Table)

Una estación de creación musical interactiva que transforma cualquier superficie en un instrumento de DJ y sintetizador en tiempo real. Utiliza visión por computadora para rastrear un puntero láser (o cursor) y traducir su posición en eventos de audio con latencia mínima.

## 🚀 Características Principales

*   **Detección de Láser en Tiempo Real:** Rastreo de precisión utilizando segmentación de color en el espacio HSV (OpenCV) optimizado para láseres de alta intensidad.
*   **Doble Banco de Sonido (A/B):** 
    *   *Banco A:* Muestras acústicas (guitarra clásica, percusión acústica).
    *   *Banco B:* Muestras electrónicas (sintetizadores retro-futuristas, pads estilo Trap/808).
*   **Motor de Mezcla (DJ):** Un plato interactivo que detecta velocidad y dirección para generar efectos de *scratch*, junto con bucles de vinilo y efectos de transición (riser/drop).
*   **Grabación de Loops (Multithreading):** Sistema de grabación de eventos que permite apilar pistas de audio (overdubbing) y reproducirlas en segundo plano sin interrumpir la interacción del usuario.
*   **Interfaz de Usuario en Pantalla (UI):** Feedback visual en tiempo real, indicadores de estado (Grabando/Reproduciendo) y sistema de recalibración en vivo.

## 🛠️ Arquitectura y Tecnologías

El sistema está construido sobre una arquitectura modular en Python:
*   **Python 3.12:** Lenguaje principal.
*   **OpenCV:** Captura de video, procesamiento de imágenes y máscaras de color para la detección del láser.
*   **Pygame:** Gestión de audio multicanal (hasta 64 canales simultáneos) para garantizar tiempos de respuesta inmediatos y reproducción polifónica.
*   **NumPy:** Operaciones matriciales rápidas para el procesamiento de los fotogramas.
*   **JSON:** Persistencia de datos para la configuración de las zonas (mapeo de coordenadas).

## 📁 Estructura del Proyecto

*   **src/**
    *   **main.py**: Bucle principal, interfaz de usuario y lógica de estados.
    *   **deteccion_laser.py**: Módulo de visión por computadora (OpenCV/HSV).
    *   **sonidos.py**: Gestión de canales y reproducción de audio (Pygame).
    *   **calibracion.py**: Herramienta interactiva para mapear las zonas.
*   **resources/sounds/**: Banco de muestras de audio (.wav).
*   **config.json**: Mapeo de sonidos por zona.
*   **requirements.txt**: Dependencias del proyecto.

## ⚙️ Instalación

1. Clona este repositorio:
   `git clone https://github.com/jaergabriel/Mesa-Musical-Interactivaa.git`

2. Instala las dependencias necesarias:
   `pip install -r requirements.txt`

3. Ejecuta el sistema:
   `python src/main.py`

*Nota: Por defecto, el sistema busca una cámara externa (`VideoCapture(1)`). Si usas la cámara integrada de tu laptop, edita `main.py` y cámbialo a `VideoCapture(0)`.*

## 🎮 Modo de Uso

*   **Cuerdas (Zonas 0-4):** Notas musicales base (Do, Re, Mi, Fa, Sol).
*   **Pads (Zonas 5-9):** Caja de ritmos y percusión.
*   **Controles (Zonas 10-15):** Cambio de banco, Grabar (REC), Reproducir (PLAY), Detener (STOP) y Borrar (DEL).
*   **Plato (Zona 16):** Superficie de mezcla y efectos.

## 👨‍💻 Autoría y Créditos

Desarrollado y diseñado por:
*   **Jaer Gabriel Pimentel Mejía** - *Software Engineering & UI Design*
*   **Tigers Joel Durán Rodríguez** - *Software Engineering & Computer Vision*

---
*Este proyecto fue desarrollado como una demostración de integración entre visión por computadora, procesamiento de audio en tiempo real y diseño de experiencia de usuario.*