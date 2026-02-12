#!/usr/bin/env python3
import os
import time
import gi
gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
gi.require_version("GdkPixbuf", "2.0")
from gi.repository import Gtk, Gdk, GLib

CIRCLE_ALPHA = 0.70  # 30% transparencia del círculo rojo

# Guarda posición aquí (universal para cualquier usuario)
POS_FILE = os.path.join(
    os.path.expanduser("~"),
    ".config",
    "nerd-dictation",
    "indicator_pos"
)

class CircleOnly(Gtk.DrawingArea):
    def __init__(self, start_time):
        super().__init__()
        self.start_time = start_time
        self.connect("draw", self.on_draw)

        self.mic_pixbuf = self.load_mic_icon(size=34, rgba=Gdk.RGBA(1, 1, 1, 1))
        GLib.timeout_add(100, self.tick)

    def tick(self):
        self.queue_draw()
        return True

    def load_mic_icon(self, size, rgba):
        theme = Gtk.IconTheme.get_default()

        # Iconos que suelen venir por defecto (Mint/Adwaita)
        candidates = [
            "audio-input-microphone-symbolic",
            "microphone-symbolic",
            "microphone-sensitivity-medium-symbolic",
            "microphone-sensitivity-low-symbolic",
            "microphone-sensitivity-high-symbolic",
            "audio-input-microphone",
        ]

        for name in candidates:
            try:
                info = theme.lookup_icon(name, size, Gtk.IconLookupFlags.FORCE_SYMBOLIC)
                if info is None:
                    continue
                result = info.load_symbolic(rgba, None, None, None)
                pixbuf = result[0] if isinstance(result, tuple) else result
                return pixbuf
            except Exception:
                try:
                    return theme.load_icon(name, size, 0)
                except Exception:
                    pass

        return None

    def on_draw(self, widget, cr):
        alloc = self.get_allocation()
        w, h = alloc.width, alloc.height

        cx, cy = w / 2, h / 2
        radius = min(w, h) * 0.48

        # círculo rojo con transparencia
        cr.set_source_rgba(0.86, 0.10, 0.10, CIRCLE_ALPHA)
        cr.arc(cx, cy, radius, 0, 6.283185307)
        cr.fill()

        # mic blanco
        if self.mic_pixbuf is not None:
            pb = self.mic_pixbuf
            icon_w, icon_h = pb.get_width(), pb.get_height()
            x = int(cx - icon_w / 2)
            y = int(cy - radius * 0.52)
            Gdk.cairo_set_source_pixbuf(cr, pb, x, y)
            cr.paint_with_alpha(1.0)
        else:
            cr.set_source_rgba(1, 1, 1, 1.0)
            cr.arc(cx, cy - radius * 0.25, radius * 0.10, 0, 6.283185307)
            cr.fill()

        # contador
        elapsed = max(0, time.time() - self.start_time)
        mm = int(elapsed // 60)
        ss = int(elapsed % 60)
        timer_txt = f"{mm:02d}:{ss:02d}"

        cr.set_source_rgba(1, 1, 1, 1.0)
        cr.select_font_face("Sans", 0, 1)  # bold
        cr.set_font_size(radius * 0.33)

        xb, yb, tw, th, xa, ya = cr.text_extents(timer_txt)
        timer_x = cx - tw / 2 - xb
        timer_y = cy + radius * 0.60
        cr.move_to(timer_x, timer_y)
        cr.show_text(timer_txt)

class Indicator(Gtk.Window):
    def __init__(self):
        super().__init__(type=Gtk.WindowType.TOPLEVEL)

        self.dragging = False
        self.drag_off_x = 0
        self.drag_off_y = 0

        self.set_decorated(False)
        self.set_resizable(False)
        self.set_skip_taskbar_hint(True)
        self.set_skip_pager_hint(True)

        # No robar teclado
        self.set_accept_focus(False)
        self.set_focus_on_map(False)

        self.set_keep_above(True)
        self.set_type_hint(Gdk.WindowTypeHint.NOTIFICATION)

        # fondo transparente real
        self.set_app_paintable(True)
        screen = self.get_screen()
        visual = screen.get_rgba_visual()
        if visual is not None:
            self.set_visual(visual)

        size = 120
        self.set_default_size(size, size)

        box = Gtk.Box()
        box.set_name("root")
        self.add(box)

        provider = Gtk.CssProvider()
        provider.load_from_data(b"#root { background-color: rgba(0,0,0,0); }")
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(),
            provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

        circle = CircleOnly(time.time())
        circle.set_size_request(size, size)
        box.pack_start(circle, True, True, 0)

        # eventos para arrastrar
        self.add_events(
            Gdk.EventMask.BUTTON_PRESS_MASK |
            Gdk.EventMask.BUTTON_RELEASE_MASK |
            Gdk.EventMask.POINTER_MOTION_MASK
        )
        self.connect("button-press-event", self.on_press)
        self.connect("button-release-event", self.on_release)
        self.connect("motion-notify-event", self.on_motion)

        self.connect("realize", self.on_realize)
        self.connect("destroy", Gtk.main_quit)

    def on_realize(self, *_):
        gdk_win = self.get_window()
        gdk_win.set_override_redirect(True)

        pos = self.load_pos()
        if pos:
            self.move(pos[0], pos[1])
        else:
            screen = Gdk.Screen.get_default()
            monitor = screen.get_primary_monitor()
            geo = screen.get_monitor_geometry(monitor)

            margin_x = 16
            margin_y = 72
            width, height = self.get_size()
            x = geo.x + geo.width - width - margin_x
            y = geo.y + margin_y
            self.move(x, y)

        self.set_keep_above(True)

    def on_press(self, _w, event):
        if event.button != 1:
            return
        self.dragging = True
        win_x, win_y = self.get_position()
        self.drag_off_x = int(event.x_root) - win_x
        self.drag_off_y = int(event.y_root) - win_y

    def on_motion(self, _w, event):
        if not self.dragging:
            return
        x = int(event.x_root) - self.drag_off_x
        y = int(event.y_root) - self.drag_off_y
        self.move(x, y)

    def on_release(self, _w, event):
        if event.button != 1:
            return
        self.dragging = False
        x, y = self.get_position()
        self.save_pos(x, y)

    def load_pos(self):
        try:
            if os.path.exists(POS_FILE):
                with open(POS_FILE, "r") as f:
                    x, y = f.read().strip().split()
                    return int(x), int(y)
        except Exception:
            pass
        return None

    def save_pos(self, x, y):
        try:
            os.makedirs(os.path.dirname(POS_FILE), exist_ok=True)
            with open(POS_FILE, "w") as f:
                f.write(f"{x} {y}\n")
        except Exception:
            pass

def main():
    Indicator().show_all()
    Gtk.main()

if __name__ == "__main__":
    main()
