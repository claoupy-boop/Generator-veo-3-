
import os
import threading
import requests
from gtts import gTTS
from moviepy.editor import ImageClip, AudioFileClip, CompositeVideoClip, VideoFileClip
from moviepy.video.fx.all import resize
from kivymd.app import MDApp
from kivy.lang import Builder
from kivy.clock import mainthread
from kivymd.uix.filemanager import MDFileManager
from kivymd.uix.label import MDLabel

KV = '''
MDScreen:
    MDBoxLayout:
        orientation: "vertical"
        padding: dp(15)
        spacing: dp(10)

        MDLabel:
            text: "🎬 Cinematic AI Video Generator PRO"
            halign: "center"
            theme_text_color: "Custom"
            text_color: 1,1,1,1
            font_style: "H5"

        MDRaisedButton:
            text: "📂 Pilih Gambar"
            on_release: app.open_file_manager()

        MDRaisedButton:
            text: "🎨 Generate AI Background"
            on_release: app.generate_ai_background()

        MDTextField:
            id: narasi
            hint_text: "Tulis narasi untuk voice-over"
            multiline: True

        MDBoxLayout:
            orientation: "horizontal"
            spacing: dp(10)

            MDCheckbox:
                id: lensflare
            MDLabel:
                text: "Lens Flare"
            MDCheckbox:
                id: particles
            MDLabel:
                text: "Particles"
            MDCheckbox:
                id: shake
            MDLabel:
                text: "Shake"

        MDLabel:
            text: "Pilih Mode:"
            halign: "center"

        MDRaisedButton:
            text: "🎬 Generate Video (YouTube)"
            on_release: app.start_generate_video('youtube')

        MDRaisedButton:
            text: "📱 Generate Video (TikTok)"
            on_release: app.start_generate_video('tiktok')

        MDProgressBar:
            id: progress
            value: 0
'''

class CinematicAIApp(MDApp):
    def build(self):
        self.theme_cls.theme_style = "Dark"
        self.file_manager = MDFileManager(select_path=self.select_path, exit_manager=self.exit_manager)
        self.image_path = None
        os.makedirs("output", exist_ok=True)
        return Builder.load_string(KV)

    def open_file_manager(self):
        self.file_manager.show(os.path.expanduser("~"))

    def exit_manager(self, *args):
        self.file_manager.close()

    def select_path(self, path):
        self.image_path = path
        self.file_manager.close()
        self.root.add_widget(MDLabel(text=f"Gambar terpilih: {os.path.basename(path)}"))

    def generate_ai_background(self):
        # Placeholder untuk AI API (contoh pakai Stable Diffusion API)
        self.image_path = "output/ai_bg.jpg"
        url = "https://image.pollinations.ai/prompt/cinematic%20landscape"
        img_data = requests.get(url).content
        with open(self.image_path, 'wb') as f:
            f.write(img_data)
        self.root.add_widget(MDLabel(text="AI Background berhasil di-generate!"))

    def start_generate_video(self, mode):
        if not self.image_path:
            self.root.add_widget(MDLabel(text="Pilih gambar dulu!", theme_text_color="Error"))
            return
        narasi_text = self.root.ids.narasi.text
        if not narasi_text:
            self.root.add_widget(MDLabel(text="Isi narasi dulu!", theme_text_color="Error"))
            return

        threading.Thread(target=self.generate_video, args=(narasi_text, mode), daemon=True).start()

    @mainthread
    def update_progress(self, val):
        self.root.ids.progress.value = val

    def generate_video(self, narasi_text, mode):
        try:
            self.update_progress(10)
            audio_path = "output/voice.mp3"
            gTTS(narasi_text, lang="id").save(audio_path)

            self.update_progress(30)
            clip = ImageClip(self.image_path).set_duration(10)
            clip = clip.set_audio(AudioFileClip(audio_path))

            # Resize sesuai mode
            if mode == 'youtube':
                clip = resize(clip, height=1080)
            else:
                clip = resize(clip, width=1080)  # TikTok 9:16

            self.update_progress(50)

            # Efek cinematic (overlay sederhana)
            overlays = []
            if self.root.ids.lensflare.active:
                overlays.append(VideoFileClip("assets/lensflare.mp4").set_duration(10).resize(clip.size))
            if self.root.ids.particles.active:
                overlays.append(VideoFileClip("assets/particles.mp4").set_duration(10).resize(clip.size))
            if self.root.ids.shake.active:
                clip = clip.fx(lambda c: c.crop(x1=5, y1=5))  # Simple shake simulation

            final_clip = CompositeVideoClip([clip] + overlays)

            self.update_progress(90)
            output_file = f"output/cinematic_{mode}.mp4"
            final_clip.write_videofile(output_file, fps=24)

            self.update_progress(100)
            print(f"Video selesai: {output_file}")

        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    CinematicAIApp().run()
