import tkinter as tk
import time
import math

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

# Function to calculate the "feels like" time adjustment
def calculate_adjustment(hour, minute, second):
    time_of_day = hour + minute / 60 + second / 3600  # Include seconds for finer granularity

    if 10 + 50 / 60 <= time_of_day < 13:  # From 10:50 AM to 1:00 PM
        # Oscillate between 12:03 PM and 12:10 PM in seconds
        min_feels_like = (12 * 3600) + (3 * 60)  # 12:03 PM in seconds
        max_feels_like = (12 * 3600) + (10 * 60)  # 12:10 PM in seconds
        center_time = (min_feels_like + max_feels_like) / 2
        amplitude = (max_feels_like - min_feels_like) / 2

        # Oscillation period matches the duration of the time window
        oscillation_period = (13 - (10 + 50 / 60)) * 3600  # Total window in seconds
        elapsed_seconds = ((hour * 3600) + (minute * 60) + second) - (10 * 3600 + 50 * 60)

        # Sine wave for oscillation
        sine_wave = math.sin(2 * math.pi * elapsed_seconds / oscillation_period)
        feels_like_seconds = center_time + amplitude * sine_wave

        adjustment = feels_like_seconds / ((hour * 3600) + (minute * 60) + second)
        return adjustment
    elif 6 <= time_of_day < 10:  # Morning: Subtle drift
        return 1.098
    elif 10.25 <= time_of_day < 15.5:  # Late Morning to Mid-Afternoon: Oscillation
        sine_wave_offset = math.sin((time_of_day - 10.25) * math.pi / 5.25)
        return 1.0 + sine_wave_offset * 0.015
    elif 15.5 <= time_of_day < 21:  # Evening: Gradual drift
        return 1.05 + 0.2 * ((time_of_day - 15.5) / 5.5)
    else:  # Night to Early Morning: Minimal oscillation
        return 1.0 + math.sin((time_of_day % 24) * math.pi / 6) * 0.005

# Function to calculate "feels like" time
def calculate_feels_like_time(hour, minute, second, adjustment):
    feels_like_total_seconds = (hour * 3600 + minute * 60 + second) * adjustment
    feels_like_hour = (feels_like_total_seconds // 3600) % 24
    feels_like_minute = (feels_like_total_seconds % 3600) // 60
    return feels_like_hour, feels_like_minute

# Function to update the clocks
def update_clocks():
    current_time = time.time()
    local_time = time.localtime(current_time)
    hour = local_time.tm_hour
    minute = local_time.tm_min
    second = local_time.tm_sec + (current_time % 1)

    speed_adjustment = calculate_adjustment(hour, minute, second)

    # Handle the "fast-forward" transition at 1:00 PM
    global transition_start_time
    if hour == 13 and minute == 0 and transition_start_time is None:
        transition_start_time = current_time  # Start of the transition

    if transition_start_time is not None:
        elapsed = current_time - transition_start_time
        if elapsed < 10:  # During the 10-second transition
            total_target_seconds = 2 * 3600 + 10 * 60  # 2:10 PM in seconds
            current_feels_like_seconds = ((hour * 3600) + (minute * 60) + second)
            feels_like_total_seconds = current_feels_like_seconds + (total_target_seconds - current_feels_like_seconds) * (elapsed / 10)

            feels_like_hour = (feels_like_total_seconds // 3600) % 24
            feels_like_minute = (feels_like_total_seconds % 3600) // 60
        else:
            # End the transition after 10 seconds
            transition_start_time = None
            feels_like_hour, feels_like_minute = 14, 10  # Lock to 2:10 PM
    else:
        # Normal behavior for "Feels Like" time
        feels_like_hour, feels_like_minute = calculate_feels_like_time(hour, minute, second, speed_adjustment)

    # Clear and redraw clock faces
    clock_canvas.delete("all")
    feels_like_canvas.delete("all")

    def draw_dial(canvas):
        canvas.create_oval(50, 50, 950, 950, width=4)
        for i in range(12):
            angle = 2 * math.pi * ((i - 3) / 12)
            x_start = 500 + 380 * math.sin(angle)
            y_start = 500 - 380 * math.cos(angle)
            x_end = 500 + 360 * math.sin(angle)
            y_end = 500 - 360 * math.cos(angle)
            canvas.create_line(x_start, y_start, x_end, y_end, fill="white", width=2)
            x_number = 500 + 420 * math.sin(angle)
            y_number = 500 - 420 * math.cos(angle)
            number = str((i + 9) % 12 or 12)
            canvas.create_text(x_number, y_number, text=number, font=("Arial", 36, "bold"), fill="white")

    draw_dial(clock_canvas)
    draw_dial(feels_like_canvas)

    def draw_hands(canvas, hour, minute, second, hand_color):
        canvas.create_line(
            500, 500,
            500 + 400 * math.sin(math.pi * (second / 30)),
            500 - 400 * math.cos(math.pi * (second / 30)),
            width=3, fill="red", capstyle=tk.ROUND
        )
        canvas.create_line(
            500, 500,
            500 + 390 * math.sin(math.pi * (minute / 30)),
            500 - 390 * math.cos(math.pi * (minute / 30)),
            width=12, fill=hand_color, capstyle=tk.ROUND
        )
        canvas.create_line(
            500, 500,
            500 + 210 * math.sin(math.pi * ((hour % 12) / 6 + minute / 360)),
            500 - 210 * math.cos(math.pi * ((hour % 12) / 6 + minute / 360)),
            width=28, fill=hand_color, capstyle=tk.ROUND
        )

    draw_hands(clock_canvas, hour, minute, second, "white")
    draw_hands(feels_like_canvas, feels_like_hour, feels_like_minute, second, "white")

    root.after(16, update_clocks)


# Add a global variable to track the transition start time
transition_start_time = None

# Create the main application window
root = tk.Tk()
root.title("Analog Clocks")
root.attributes("-fullscreen", True)
root.configure(bg="black")

clock_canvas = ScaledCanvas(root, offset_x=0, width=1688, height=1688, bg="black")
clock_canvas.place(x=round(35 * S) + 300, y=round(90 * S))
feels_like_canvas = ScaledCanvas(root, offset_x=0, width=1688, height=1688, bg="black")
feels_like_canvas.place(x=round(875 * S) + 300, y=round(90 * S))

clock_title = tk.Label(root, text="ACTUAL Time", font=("Arial", round(36 * S), "bold"), fg="white", bg="black")
clock_title.place(x=round(380 * S) + 300, y=round(1080 * S))
feels_like_title = tk.Label(
    root, text="\"Feels Like\"® Time", font=("Arial", round(36 * S), "bold"), fg="white", bg="black"
)
feels_like_title.place(x=round(1140 * S) + 300, y=round(1080 * S))

# Start the clock updates
update_clocks()
root.mainloop()
