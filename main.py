from kivy.app import App
from kivy.uix.widget import Widget
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.boxlayout import BoxLayout
from kivy.graphics import Color, Ellipse, Line
from kivy.clock import Clock
from kivy.core.window import Window
import pyttsx3
import threading
import math
import colorsys

Window.clearcolor = (0, 0, 0, 1)  # black background

def hsv_to_rgba(h, s, v, a=1):
    r, g, b = colorsys.hsv_to_rgb(h, s, v)
    return (r, g, b, a)

class Ripple(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.rings = 4
        self.max_radius = 190
        self.min_radius = 40
        self.ring_width = 5
        self.ring_spacing = (self.max_radius - self.min_radius) / self.rings
        self.time = 0

        Clock.schedule_interval(self.update_canvas, 1/60)

    def update_canvas(self, dt):
        self.time += dt
        self.canvas.clear()
        center_x, center_y = self.center

        with self.canvas:
            # Draw multiple glowing ripple rings with color cycling
            for i in range(self.rings):
                # Progress controls how expanded & faded ring is
                progress = (self.time * 0.8 - i * 0.4) % 1
                radius = self.min_radius + progress * self.ring_spacing * self.rings
                alpha = max(0, 1 - progress) ** 3  # smoother fade

                # Hue cycles slowly over time and ring index
                hue = (self.time * 0.1 + i / self.rings) % 1.0
                r, g, b, _ = hsv_to_rgba(hue, 1, 1, alpha * 0.7)
                Color(r, g, b, alpha * 0.7)

                Line(circle=(center_x, center_y, radius), width=self.ring_width, cap='round')

            # Draw glowing center pulse with layered translucent circles for glow effect
            pulse = (math.sin(self.time * 3) + 1) / 2 * 0.6 + 0.3
            for glow_radius, glow_alpha in [(35, pulse * 0.2), (28, pulse * 0.35), (20, pulse)]:
                Color(0.0, 0.7, 1, glow_alpha)
                Ellipse(pos=(center_x - glow_radius, center_y - glow_radius), size=(glow_radius * 2, glow_radius * 2))


class RestaurantSpeaker(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.padding = 40
        self.spacing = 20

        from kivy.uix.relativelayout import RelativeLayout
        container = RelativeLayout(size_hint=(1, 0.75))

        self.ripple = Ripple(size_hint=(1, 1))
        container.add_widget(self.ripple)

        self.center_label = Label(
            text="Restaurant AI",
            font_size='36sp',
            bold=True,
            color=(0.0, 0.7, 1, 1),
            size_hint=(None, None),
            size=(220, 60),
            pos_hint={'center_x': 0.5, 'center_y': 0.5},
            halign='center',
            valign='middle'
        )
        self.center_label.bind(size=self.center_label.setter('text_size'))
        container.add_widget(self.center_label)

        self.add_widget(container)

        self.speak_button = Button(
            text='Tap to Hear',
            size_hint=(0.35, 0.12),
            pos_hint={'center_x': 0.5},
            background_normal='',
            background_color=(0.0, 0.7, 1, 1),
            color=(1, 1, 1, 1),
            font_size='20sp',
            bold=True,
            # Add simple hover animation effect using press/release
        )
        self.speak_button.bind(on_press=self.start_speaking)
        self.speak_button.bind(on_press=self.on_button_press)
        self.speak_button.bind(on_release=self.on_button_release)
        self.add_widget(self.speak_button)

        self.engine = pyttsx3.init()
        self.restaurants = [
            "Mizan Restaurant",
            "Rehmaniya",
            "Kabbab-e-Hayat",
            "Dastarkhwan",
            "Zyka"
        ]

        self.speech_thread = None

    def on_button_press(self, instance):
        # brighten button color on press
        instance.background_color = (0.0, 0.9, 1, 1)

    def on_button_release(self, instance):
        # revert button color on release
        instance.background_color = (0.0, 0.7, 1, 1)

    def speak(self, text):
        self.engine.say(text)
        self.engine.runAndWait()

    def speak_restaurants(self):
        self.speak("Hello Faraz, here are the top 5 restaurants near you. "
                   "1. Mizan Restaurant located in Chetak Circle, 2. Rehmaniya located in Shikhsa Bhawan, 3. Kabbab-e-Hayat located in Haatipole, "
                   "4. Dastarkhwan located in Haatipole, 5. Zyka located in Khan Ji Peer.")
        for i, name in enumerate(self.restaurants, start=1):
            self.speak(f"Number {i}: {name}")

    def start_speaking(self, instance):
        if self.speech_thread and self.speech_thread.is_alive():
            self.engine.stop()
        self.speech_thread = threading.Thread(target=self.speak_restaurants, daemon=True)
        self.speech_thread.start()

class RestaurantApp(App):
    def build(self):
        return RestaurantSpeaker()

if __name__ == '__main__':
    RestaurantApp().run()
