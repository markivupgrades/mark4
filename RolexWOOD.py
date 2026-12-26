#!/usr/bin/env python

import tkinter as tk
import time
import math
from datetime import datetime
import os

# One pivot for the cap and all hands. Bigger X = right, smaller Y = up
CENTER_X, CENTER_Y = 981, 631

# 4K scaling: the art was enlarged 168.75% and centered on a 3840x2160 screen
S = 1.6875

def px(x):
    """Old left-to-right position -> 4K position"""
    return x * S + 247.5

def py(y):
    """Old top-to-bottom position -> 4K position"""
    return y * S

class Clock:
    def __init__(self):
        self.root = tk.Tk()
        self.root.attributes("-fullscreen", True)
        self.canvas = tk.Canvas(self.root, width=3840, height=2160, bg='black', highlightthickness=0)
        self.canvas.pack(fill='both', expand=True)

        base_path = "/home/pi/Rolex/png"

        self.background_image = tk.PhotoImage(file=os.path.join(base_path, "RolexWOOD.png"))
        self.weekday_images = {
            "Mon": tk.PhotoImage(file=os.path.join(base_path, "Monday.png")),
            "Tue": tk.PhotoImage(file=os.path.join(base_path, "Tuesday.png")),
            "Wed": tk.PhotoImage(file=os.path.join(base_path, "Wednesday.png")),
            "Thu": tk.PhotoImage(file=os.path.join(base_path, "Thursday.png")),
            "Fri": tk.PhotoImage(file=os.path.join(base_path, "Friday.png")),
            "Sat": tk.PhotoImage(file=os.path.join(base_path, "Saturday.png")),
            "Sun": tk.PhotoImage(file=os.path.join(base_path, "Sunday.png"))
        }

    def draw_static_layers(self):
        self.canvas.create_image(1920, 1080, image=self.background_image, anchor='center')
        now = datetime.now()
        self.draw_date(now.day, now.strftime("%a"))
        self.draw_center_ovals()


    def draw_center_ovals(self):
        x0 = px(CENTER_X)
        y0 = py(CENTER_Y)
        self.canvas.create_oval(x0-44*S, y0-44*S, x0+44*S, y0+44*S, fill='#FCF2E3')
        self.canvas.create_oval(x0-38*S, y0-38*S, x0+38*S, y0+38*S, fill='black')
        self.canvas.create_oval(x0-34*S, y0-34*S, x0+34*S, y0+34*S, fill='black')

    def draw_date(self, day, weekday):
        self.canvas.create_image(px(980), py(148), image=self.weekday_images[weekday], anchor='center')
        self.canvas.create_text(px(1387), py(634), text=day, font=('Copperplate', round(64 * S)), fill='black')
        self.canvas.create_text(px(1385), py(632), text=day, font=('Copperplate', round(64 * S)), fill='#FCF2E3', anchor='center')

    def draw_hands(self, hour, minute):
        x0 = px(CENTER_X)
        y0 = py(CENTER_Y)
        hour_angle = (hour % 12 + minute / 60) * math.pi / 6
        minute_angle = minute * math.pi / 30

        hour_x = x0 + 310 * S * math.sin(hour_angle)
        hour_y = y0 - 310 * S * math.cos(hour_angle)
        minute_x = x0 + 520 * S * math.sin(minute_angle)
        minute_y = y0 - 520 * S * math.cos(minute_angle)

        self.canvas.create_line(x0, y0, hour_x, hour_y, width=42*S, fill='black', capstyle=tk.ROUND, tags='main_hands')
        self.canvas.create_line(
            x0 + (hour_x - x0) * ((310 - 60) / 310),
            y0 + (hour_y - y0) * ((310 - 60) / 310),
            x0 + (hour_x - x0) * ((310 - 15) / 310),
            y0 + (hour_y - y0) * ((310 - 15) / 310),
            fill='#FCF2E3', width=14*S, capstyle=tk.ROUND, tags='main_hands'
        )

        self.canvas.create_line(x0, y0, minute_x, minute_y, width=25*S, fill='black', capstyle=tk.ROUND, tags='main_hands')
        self.canvas.create_line(
            x0 + (minute_x - x0) * ((520 - 70) / 520),
            y0 + (minute_y - y0) * ((520 - 70) / 520),
            x0 + (minute_x - x0) * ((520 - 20) / 520),
            y0 + (minute_y - y0) * ((520 - 20) / 520),
            fill='#FCF2E3', width=12*S, capstyle=tk.ROUND, tags='main_hands'
        )

    def update_main_hands(self):
        self.canvas.delete('main_hands')
        now = datetime.now()
        self.draw_hands(now.hour, now.minute)
        self.root.after(1000, self.update_main_hands)

    def draw_second_hand(self):
        now = datetime.now()
        seconds = now.second + now.microsecond / 1_000_000
        angle = math.radians(seconds * 6)

        second_center_x = px(CENTER_X)
        second_center_y = py(CENTER_Y)
        second_x = second_center_x + 542 * S * math.sin(angle)
        second_y = second_center_y - 542 * S * math.cos(angle)

        self.canvas.create_line(second_center_x, second_center_y, second_x, second_y, width=8*S, fill='black', capstyle=tk.ROUND, tags='second_hand')

        marker_start_x = second_center_x + (second_x - second_center_x) * ((542 - 67) / 542)
        marker_start_y = second_center_y + (second_y - second_center_y) * ((542 - 67) / 542)
        marker_end_x = second_center_x + (second_x - second_center_x) * ((542 - 15) / 542)
        marker_end_y = second_center_y + (second_y - second_center_y) * ((542 - 15) / 542)

        self.canvas.create_line(marker_start_x, marker_start_y, marker_end_x, marker_end_y, fill='#fcf2e3', width=5*S, capstyle=tk.ROUND, tags='second_hand')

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