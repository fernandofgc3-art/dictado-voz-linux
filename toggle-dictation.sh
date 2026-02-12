#!/bin/bash
export DISPLAY=:0
export XAUTHORITY="$HOME/.Xauthority"

LOCK_FILE="/tmp/dictado_activo"
INDICATOR_PID="/tmp/dictado_indicator.pid"

# --- Carpeta donde está este script (no depende del usuario ni de /home/fercho) ---
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"

# Asumimos que el proyecto nerd-dictation está en la misma carpeta que este script
NERD_DIR="$SCRIPT_DIR"
INDICATOR="$NERD_DIR/dictation_indicator.py"

cd "$NERD_DIR" || exit 1

start_indicator() {
    # Evita duplicados
    if [ -f "$INDICATOR_PID" ] && kill -0 "$(cat "$INDICATOR_PID")" 2>/dev/null; then
        return 0
    fi
    nohup "$INDICATOR" >/dev/null 2>&1 &
    echo $! > "$INDICATOR_PID"
}

stop_indicator() {
    if [ -f "$INDICATOR_PID" ]; then
        PID="$(cat "$INDICATOR_PID")"
        kill "$PID" 2>/dev/null
        rm -f "$INDICATOR_PID"
    fi
    pkill -f "dictation_indicator.py" 2>/dev/null
}

if [ -f "$LOCK_FILE" ]; then
    # --- APAGAR ---
    pkill -f "nerd-dictation.py" 2>/dev/null
    ./nerd-dictation end 2>/dev/null
    rm -f "$LOCK_FILE"

    stop_indicator

    notify-send "Dictado" "Micrófono APAGADO" -t 2000
else
    # --- ENCENDER ---
    pkill -f "nerd-dictation.py" 2>/dev/null

    touch "$LOCK_FILE"

    ./nerd-dictation begin >/dev/null 2>&1 &

    start_indicator

    notify-send "Dictado" "Micrófono ENCENDIDO" -t 1200
fi
