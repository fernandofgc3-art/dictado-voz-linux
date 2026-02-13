# Dictado por Voz para Linux

Este proyecto permite integrar un sistema de dictado por voz rápido y privado en cualquier distribución de Linux, optimizado para Linux Mint.

## Instalación de dependencias

Copia y pega este comando en tu terminal para instalar todos los componentes necesarios del sistema y el motor de voz:

sudo apt update && sudo apt install -y python3-pip xdotool libpulse0 python3-gi gir1.2-gtk-3.0 && pip install vosk --break-system-packages

Configuración del modelo de voz
Busca en Google "vosk model" y entra en el primer enlace oficial.

Descarga el modelo en tu idioma (puedes elegir el modelo pesado para mayor precisión o el liviano para mayor velocidad; ambos funcionan).

En tu carpeta personal, presiona la combinación de teclas Ctrl + H para mostrar las carpetas ocultas.

Entra en la carpeta .config y crea dentro una carpeta llamada nerd-dictation.

Descomprime el modelo descargado dentro de la carpeta nerd-dictation y cámbiale el nombre a la carpeta del modelo por "model" (todo en minúsculas). La ruta final debe ser ~/.config/nerd-dictation/model/.


