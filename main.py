import generate_sounds # Auto generates sounds if missing
from kivy.app import App
from kivy.uix.screenmanager import ScreenManager
from screens import StartScreen, GameScreen, GameOverScreen, LeaderboardScreen

class SnakeApp(App):
    def build(self):
        self.title = "Snake Reborn Advanced"
        sm = ScreenManager()
        sm.add_widget(StartScreen(name='start'))
        sm.add_widget(GameScreen(name='game'))
        sm.add_widget(GameOverScreen(name='gameover'))
        sm.add_widget(LeaderboardScreen(name='leaderboard'))
        return sm

if __name__ == "__main__":
    SnakeApp().run()
