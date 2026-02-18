from PySide6.QtCore import QUrl
from PySide6.QtMultimedia import QMediaPlayer, QAudioOutput

class Audio():#класс для управления аудио

    def __init__(self):

        self.player = QMediaPlayer()
        self.audio_output = QAudioOutput()
        self.player.setAudioOutput(self.audio_output)
        self.audio_output.setVolume(0.1)

        self.audio_position = None
        self.audio_path = None

    def play_audio(self, audio_path: str): #начало проигрывание аудио

        url = QUrl.fromLocalFile(audio_path)
        self.player.setSource(url)
        self.player.play()
        self.audio_path = audio_path


    def resume_audio(self):#возобновление аудио

        duration = self.get_player_duration()
        position = self.get_player_position()

        if not (duration > 0 and position >= duration - 100):
            self.player.setPosition(self.audio_position)
        self.player.play()

    def turn_off_audio(self):
        self.player.pause()

    def stop_audio(self):
        self.audio_position = self.player.position()
        self.player.stop()

    def set_volume(self, volume: float):
        self.audio_output.setVolume(volume)

    def save_audio_position(self, position):#сохранение места позиции аудио
        self.audio_position = position

    def set_audio_position(self, position): #назначение позиции в аудио
        self.player.setPosition(position)

    def get_player_duration(self):
        return self.player.duration()

    def get_player_position(self):
        return self.player.position()

    def get_player_state(self):
        return self.player.playbackState()

    def set_speed_player(self, speed_multiplier: float):

        self.audio_position = self.player.position()
        self.player.setPlaybackRate(speed_multiplier)
        self.player.play()
        self.player.setPosition(self.audio_position)
