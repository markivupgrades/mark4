#!/usr/bin/env python

import tkinter as tk
import time
import math
import os  # ✅ Added for absolute path handling

CENTER_X, CENTER_Y = 984, 635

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
        self.canvas = ScaledCanvas(self.root, width=3840, height=2160, bg='black')
        self.canvas.pack(fill='both', expand=True)

        # 🔧 Use absolute path for background image
        image_path = os.path.join("/home/pi/Rolex/png", "RolexCRAZY.png")
        self.background_image = tk.PhotoImage(file=image_path)

    def draw_static_layers(self):
        self.canvas.create_image(0, 0, image=self.background_image, anchor='nw')
        self.draw_center_ovals()

    def draw_hands(self, hour, minute):
        x0 = CENTER_X
        y0 = CENTER_Y
        hour_angle = (hour % 12 + minute / 60) * math.pi / 6
        minute_angle = minute * math.pi / 30

        hour_x = x0 + 290 * math.sin(hour_angle)
        hour_y = y0 - 290 * math.cos(hour_angle)
        minute_x = x0 + 550 * math.sin(minute_angle)
        minute_y = y0 - 550 * math.cos(minute_angle)

        self.canvas.create_line(x0, y0, hour_x, hour_y, width=54, fill='black', capstyle=tk.ROUND, tags='main_hands')
        self.canvas.create_line(x0, y0, hour_x, hour_y, width=50, fill='white', capstyle=tk.ROUND, tags='main_hands')
        self.canvas.create_oval(hour_x-10, hour_y-10, hour_x+10, hour_y+10, fill='gray', tags='main_hands')

        self.canvas.create_line(x0, y0, minute_x, minute_y, width=29, fill='black', capstyle=tk.ROUND, tags='main_hands')
        self.canvas.create_line(x0, y0, minute_x, minute_y, width=25, fill='white', capstyle=tk.ROUND, tags='main_hands')

        minute_oval_x = minute_x - 10 * math.sin(minute_angle)
        minute_oval_y = minute_y + 10 * math.cos(minute_angle)
        self.canvas.create_oval(minute_oval_x-5, minute_oval_y-5, minute_oval_x+5, minute_oval_y+5, fill='gray', tags='main_hands')

    def update_main_hands(self):
        self.canvas.delete('main_hands')
        now = time.localtime()
        self.draw_hands(now.tm_hour, now.tm_min)
        self.root.after(1000, self.update_main_hands)

    def draw_center_ovals(self):
        x0 = CENTER_X
        y0 = CENTER_Y
        self.canvas.create_oval(x0-44, y0-44, x0+44, y0+44, fill='white')
        self.canvas.create_oval(x0-38, y0-38, x0+38, y0+38, fill='black')
        self.canvas.create_oval(x0-34, y0-34, x0+34, y0+34, fill='white')

    def draw_second_hand(self):
        now = time.localtime()
        second_angle = now.tm_sec * math.pi / 30

        x0 = CENTER_X
        y0 = CENTER_Y
        second_x = x0 + 560 * math.sin(second_angle)
        second_y = y0 - 560 * math.cos(second_angle)

        self.canvas.create_line(x0, y0, second_x, second_y, width=10, fill='black', capstyle=tk.ROUND, tags='second_hand')
        self.canvas.create_line(x0, y0, second_x, second_y, width=8, fill='white', capstyle=tk.ROUND, tags='second_hand')

        second_oval_x = second_x - 10 * math.sin(second_angle)
        second_oval_y = second_y + 10 * math.cos(second_angle)
        self.canvas.create_oval(second_oval_x-2, second_oval_y-2, second_oval_x+2, second_oval_y+2, fill='gray', tags='second_hand')

    def update_second_hand(self):
        self.canvas.delete('second_hand')
        self.draw_second_hand()
        self.root.after(50, self.update_second_hand)

    def exit_clock(self):
        self.root.destroy()

    def run(self):
        self.draw_static_layers()
        self.update_main_hands()
        self.update_second_hand()
        self.root.after(3600000, self.exit_clock)
        self.root.mainloop()

if __name__ == '__main__':
    Clock().run()