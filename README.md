# Dictado por Voz Profesional para Linux

Este proyecto permite integrar un sistema de dictado por voz rápido, privado y eficiente en cualquier distribución de Linux (optimizado para Linux Mint).

## Instalación Rápida

Copia y pega este comando en tu terminal para instalar todas las dependencias necesarias:

sudo apt update && sudo apt install -y python3-pip xdotool libpulse0 python3-gi gir1.2-gtk-3.0 && pip install vosk --break-system-packages

Configuración

Descarga el modelo de voz: Consigue el modelo de Vosk para español, descomprime el zip , cambiale el nombre a model y colócalo en ~/.config/nerd-dictation/model/.

Descarga estos scripts: Coloca dictation_indicator.py y toggle-dictation.sh en la carpeta ~/nerd-dictation/.

Permisos: Dale permisos de ejecución a los archivos:

chmod +x ~/nerd-dictation/*.sh
chmod +x ~/nerd-dictation/*.py

Atajo de Teclado: Configura tu sistema para que ejecute el script al presionar Super + H.

