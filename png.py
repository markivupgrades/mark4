#!/usr/bin/env python

import tkinter as tk
import time
import math
from datetime import datetime

CENTER_X, CENTER_Y = 982, 632

# ---- 4K scaling: layout below is still written in the old 1920x1280 numbers ----
S = 1.6875
OFFSET_X = 247.5   # centers the enlarged face on a 3840x2160 screen

class ScaledCanvas(tk.Canvas):
    """A Canvas that enlarges positions, line widths and fonts as they are drawn."""
    def __init__(self, master, offset_x=OFFSET_X, **kw):
        self.offset_x = offset_x
        kw.update(highlightthickness=0)
        super().__init__(master, **kw)

    def _pts(self, c):
        return [v * S + (self.offset_x if i % 2 == 0 else 0) for i, v in enumerate(c)]

    def _opts(self, kw):
        if 'width' in kw:
            kw['width'] = kw['width'] * S
        if 'font' in kw:
            f = kw['font']
            kw['font'] = (f[0], round(f[1] * S)) + tuple(f[2:])
        return kw

    def create_line(self, *c, **kw):
        return super().create_line(*self._pts(c), **self._opts(kw))

    def create_oval(self, *c, **kw):
        return super().create_oval(*self._pts(c), **self._opts(kw))

    def create_text(self, *c, **kw):
        return super().create_text(*self._pts(c), **self._opts(kw))

    def create_image(self, x, y, **kw):
        if (x, y) == (0, 0):   # the clock face: center it on the screen
            kw['anchor'] = 'center'
            return super().create_image(1920, 1080, **kw)
        return super().create_image(*self._pts((x, y)), **kw)

class Clock:
    def __init__(self):
        self.root = tk.Tk()
        self.root.attributes("-fullscreen", True)
        self.canvas = ScaledCanvas(self.root, width=3840, height=2160, bg="#0a1a2f")  # deep navy background
        self.canvas.pack(fill='both', expand=True)

    def draw_static_layers(self):
        # Add a vignette oval for subtle depth
        self.canvas.create_oval(
            200, 100, 2360, 1340,  # inset from edges
            fill="#13294b", outline="#13294b"
        )

        # Draw the date text
        now = datetime.now()
        self.draw_date(now.day)

    def draw_date(self, day):
        self.canvas.create_text(1397, 637, text=day, font=('Copperplate', 64), fill='black')
        self.canvas.create_text(1395, 635, text=day, font=('Copperplate', 64), fill='white', anchor='center')

    def draw_hands(self, hour, minute):
        x0 = CENTER_X
        y0 = CENTER_Y
        hour_angle = (hour % 12 + minute / 60) * math.pi / 6
        minute_angle = minute * math.pi / 30

        hour_x = x0 + 310 * math.sin(hour_angle)
        hour_y = y0 - 310 * math.cos(hour_angle)
        minute_x = x0 + 520 * math.sin(minute_angle)
        minute_y = y0 - 520 * math.cos(minute_angle)

        self.canvas.create_line(x0, y0, hour_x, hour_y, width=42, fill='white', capstyle=tk.ROUND, tags='hands')
        self.canvas.create_line(
            x0 + (hour_x - x0) * ((310 - 60) / 310),
            y0 + (hour_y - y0) * ((310 - 60) / 310),
            x0 + (hour_x - x0) * ((310 - 15) / 310),
            y0 + (hour_y - y0) * ((310 - 15) / 310),
            fill='gray30', width=10, capstyle=tk.ROUND, tags='hands'
        )

        self.canvas.create_line(x0, y0, minute_x, minute_y, width=25, fill='white', capstyle=tk.ROUND, tags='hands')
        self.canvas.create_line(
            x0 + (minute_x - x0) * ((520 - 70) / 520),
            y0 + (minute_y - y0) * ((520 - 70) / 520),
            x0 + (minute_x - x0) * ((520 - 20) / 520),
            y0 + (minute_y - y0) * ((520 - 20) / 520),
            fill='gray30', width=9, capstyle=tk.ROUND, tags='hands'
        )

        self.canvas.create_oval(x0-44, y0-44, x0+44, y0+44, fill='#FCF2E3', tags='hands')
        self.canvas.create_oval(x0-38, y0-38, x0+38, y0+38, fill='black', tags='hands')
        self.canvas.create_oval(x0-34, y0-34, x0+34, y0+34, fill='white', tags='hands')

    def draw_second_hand(self, second):
        angle = math.radians(second * 6)
        x0 = CENTER_X - 4
        y0 = CENTER_Y + 4
        x = x0 + 542 * math.sin(angle)
        y = y0 - 542 * math.cos(angle)

        self.canvas.create_line(x0, y0, x, y, width=8, fill='white', capstyle=tk.ROUND, tags='second_hand')

        marker_start_x = x0 + (x - x0) * ((542 - 67) / 542)
        marker_start_y = y0 + (y - y0) * ((542 - 67) / 542)
        marker_end_x = x0 + (x - x0) * ((542 - 15) / 542)
        marker_end_y = y0 + (y - y0) * ((542 - 15) / 542)

        self.canvas.create_line(marker_start_x, marker_start_y, marker_end_x, marker_end_y,
                                fill='gray30', width=5, capstyle=tk.ROUND, tags='second_hand')

    def update_clock(self):
        now = datetime.now()
        self.canvas.delete('hands')
        self.canvas.delete('second_hand')
        self.draw_hands(now.hour, now.minute)
        self.draw_second_hand(now.second + now.microsecond / 1_000_000)
        self.root.after(20, self.update_clock)

    def exit_clock(self):
        self.root.destroy()

    def run(self):
        self.draw_static_layers()
        self.update_clock()
        self.root.after(3600000, self.exit_clock)
        self.root.mainloop()

if __name__ == '__main__':
    Clock().run()
