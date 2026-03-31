from kivy.uix.screenmanager import Screen
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import InstructionGroup, Color, Rectangle, RoundedRectangle, Ellipse
from kivy.metrics import dp
from kivy.core.audio import SoundLoader
import random
import os

import settings
import storage
from game_objects import Snake, EnemySnake, Consumable

class StartScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.layout = BoxLayout(orientation='vertical', spacing=dp(10), padding=dp(50))
        self.add_widget(self.layout)
        
    def on_pre_enter(self, *args):
        self.layout.clear_widgets()
        theme = settings.THEMES[settings.current_theme]
        Window.clearcolor = theme["bg"]
        
        title = Label(text="SNAKE REBORN", font_size=dp(48), bold=True, color=theme["text"], size_hint=(1, 0.4))
        self.layout.add_widget(title)
        
        btn_start = Button(text="Start Game", font_size=dp(24), background_color=theme["btn_bg"], size_hint=(1, 0.2))
        btn_start.bind(on_release=lambda x: setattr(self.manager, 'current', 'game'))
        self.layout.add_widget(btn_start)
        
        btn_lb = Button(text="Leaderboard", font_size=dp(24), background_color=theme["btn_bg"], size_hint=(1, 0.2))
        btn_lb.bind(on_release=lambda x: setattr(self.manager, 'current', 'leaderboard'))
        self.layout.add_widget(btn_lb)
        
        diff_layout = BoxLayout(orientation='horizontal', spacing=dp(10), size_hint=(1, 0.2))
        self.btn_diff = Button(text=f"Diff: {settings.current_difficulty}", background_color=theme["btn_bg"])
        self.btn_diff.bind(on_release=self.toggle_difficulty)
        diff_layout.add_widget(self.btn_diff)
        
        self.btn_theme = Button(text=f"Theme: {settings.current_theme.capitalize()}", background_color=theme["btn_bg"])
        self.btn_theme.bind(on_release=self.toggle_theme)
        diff_layout.add_widget(self.btn_theme)
        
        self.layout.add_widget(diff_layout)
        
    def toggle_difficulty(self, btn):
        diffs = list(settings.DIFFICULTIES.keys())
        idx = (diffs.index(settings.current_difficulty) + 1) % len(diffs)
        settings.current_difficulty = diffs[idx]
        self.btn_diff.text = f"Diff: {settings.current_difficulty}"
        
    def toggle_theme(self, btn):
        settings.current_theme = "light" if settings.current_theme == "dark" else "dark"
        self.btn_theme.text = f"Theme: {settings.current_theme.capitalize()}"
        self.on_pre_enter()

class LeaderboardScreen(Screen):
    def on_pre_enter(self, *args):
        self.clear_widgets()
        theme = settings.THEMES[settings.current_theme]
        Window.clearcolor = theme["bg"]
        
        layout = BoxLayout(orientation='vertical', padding=dp(20), spacing=dp(10))
        self.add_widget(layout)
        
        layout.add_widget(Label(text="LEADERBOARD", font_size=dp(40), bold=True, color=theme["text"], size_hint=(1, 0.2)))
        
        board = storage.load_leaderboard()
        board_text = ""
        for i, entry in enumerate(board):
            board_text += f"{i+1}. {entry['name']} - {entry['score']}\n"
            
        if not board_text:
            board_text = "No scores yet!"
            
        layout.add_widget(Label(text=board_text, font_size=dp(20), color=theme["text"], size_hint=(1, 0.6)))
        
        btn_back = Button(text="Back", font_size=dp(24), background_color=theme["btn_bg"], size_hint=(1, 0.2))
        btn_back.bind(on_release=lambda x: setattr(self.manager, 'current', 'start'))
        layout.add_widget(btn_back)

class GameScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.sound_enabled = True
        self.eat_sound = SoundLoader.load(os.path.join("sounds", "eat.wav"))
        self.die_sound = SoundLoader.load(os.path.join("sounds", "die.wav"))
        
        self.layout = FloatLayout()
        self.add_widget(self.layout)
        
        self.bg_ig = InstructionGroup()
        self.game_ig = InstructionGroup()
        self.layout.canvas.add(self.bg_ig)
        self.layout.canvas.add(self.game_ig)
        
        self.hud = FloatLayout(size_hint=(1, None), height=dp(55), pos_hint={'top': 1})
        self.layout.add_widget(self.hud)
        
        self.score_label = Label(text="Score: 0", font_size=dp(18), pos_hint={'x': 0.05, 'center_y': 0.5}, size_hint=(None, 1))
        self.hud.add_widget(self.score_label)
        
        self.rewards_label = Label(text="Rewards: 0", font_size=dp(18), pos_hint={'right': 0.75, 'center_y': 0.5}, size_hint=(None, 1))
        self.hud.add_widget(self.rewards_label)
        
        self.btn_sound = Button(text="Sound: ON", size_hint=(None, 0.7), width=dp(90), 
                                pos_hint={'right': 0.95, 'center_y': 0.5}, background_color=(0.2, 0.5, 0.8, 1))
        self.btn_sound.bind(on_release=self.toggle_sound)
        self.hud.add_widget(self.btn_sound)

        self._keyboard = getattr(Window, 'request_keyboard', lambda *x: None)(self._keyboard_closed, self)
        if self._keyboard:
            self._keyboard.bind(on_key_down=self._on_keyboard_down)
        else:
            Window.bind(on_key_down=self._on_keyboard_down)

    def toggle_sound(self, btn):
        self.sound_enabled = not self.sound_enabled
        self.btn_sound.text = "Sound: ON" if self.sound_enabled else "Sound: OFF"

    def on_enter(self):
        theme = settings.THEMES[settings.current_theme]
        Window.clearcolor = theme["bg"]
        self.score_label.color = theme["text"]
        self.rewards_label.color = theme["text"]
        self.start_game()
        
    def start_game(self):
        if hasattr(self, 'player') and self.player: self.player.destroy()
        if hasattr(self, 'enemies'):
            for e in self.enemies: e.destroy()
        
        self.block_size = dp(25)
        self.score = 0
        self.rewards = 0
        self.is_dead = False
        
        self.max_x = int(Window.width / self.block_size) - 1
        self.max_y = int((Window.height - dp(55)) / self.block_size) - 1
        if self.max_x < 5: self.max_x = 10
        if self.max_y < 5: self.max_y = 10
        
        self.player = Snake((5, 5), color=(0.1, 0.5, 1.0)) # Deep Blue 
        
        self.enemies = []
        for i in range(5):
            pos = (random.randint(8, self.max_x-2), random.randint(2, self.max_y-2))
            self.enemies.append(EnemySnake(pos, color=(1.0, 0.8, 0.1))) # Same Uniform Color
        
        diff_cfg = settings.DIFFICULTIES[settings.current_difficulty]
        self.speed = diff_cfg["speed"]
        
        self.obstacles = []
        for _ in range(diff_cfg["obstacles"]):
            px = random.randint(0, self.max_x)
            py = random.randint(0, self.max_y)
            if (px, py) not in self.player.body:
                self.obstacles.append((px, py))
                
        self.reward_item = None
        self.food = Consumable(self._random_pos(), item_type='food')
        
        self.update_ui()
        Clock.unschedule(self.update)
        Clock.schedule_interval(self.update, self.speed)

    def _get_all_bodies(self):
        all_b = list(self.player.body)
        for e in self.enemies:
            all_b.extend(e.body)
        return all_b

    def _random_pos(self):
        for _ in range(100):
            p = (random.randint(0, self.max_x), random.randint(0, self.max_y))
            if p not in self._get_all_bodies() and p not in self.obstacles:
                if not self.reward_item or p != self.reward_item.pos:
                    if hasattr(self, 'food'):
                        if p != self.food.pos: return p
                    else: return p
        return (1,1)

    def _keyboard_closed(self):
        if self._keyboard:
            self._keyboard.unbind(on_key_down=self._on_keyboard_down)
            self._keyboard = None

    def _on_keyboard_down(self, keyboard, keycode, text, modifiers, *args):
        k = keycode[1] if isinstance(keycode, tuple) else keycode
        d = self.player.direction
        if k in ('up', 'w') and d[1] != -1: self.player.set_direction((0, 1))
        elif k in ('down', 's') and d[1] != 1: self.player.set_direction((0, -1))
        elif k in ('left', 'a') and d[0] != 1: self.player.set_direction((-1, 0))
        elif k in ('right', 'd') and d[0] != -1: self.player.set_direction((1, 0))
        return True
        
    def on_touch_down(self, touch):
        if touch.y > Window.height - dp(55):
            return super().on_touch_down(touch)
        if hasattr(self, 'player') and self.player.body:
            head_x = self.player.body[0][0] * self.block_size
            head_y = self.player.body[0][1] * self.block_size
            dx, dy = touch.x - head_x, touch.y - head_y
            d = self.player.direction
            if abs(dx) > abs(dy):
                if dx > 0 and d[0] != -1: self.player.set_direction((1, 0))
                elif dx < 0 and d[0] != 1: self.player.set_direction((-1, 0))
            else:
                if dy > 0 and d[1] != -1: self.player.set_direction((0, 1))
                elif dy < 0 and d[1] != 1: self.player.set_direction((0, -1))
        return True

    def update(self, dt):
        if self.is_dead: return
        
        self.food.tick()
        if self.reward_item: self.reward_item.tick()
        
        self.player.direction = self.player.next_direction
        head = self.player.body[0]
        n_head = (head[0] + self.player.direction[0], head[1] + self.player.direction[1])
        
        hit_enemy = False
        for e in self.enemies:
            if n_head in e.body:
                hit_enemy = True
                break
        
        if (not (0 <= n_head[0] <= self.max_x) or 
            not (0 <= n_head[1] <= self.max_y) or 
            n_head in self.player.body or 
            n_head in self.obstacles or hit_enemy):
            self.die()
            return
            
        self.player.move(n_head)
        
        ate_food = False
        if n_head == self.food.pos:
            self.score += 10
            ate_food = True
            if self.sound_enabled and self.eat_sound: self.eat_sound.play()
            self.food = Consumable(self._random_pos(), item_type='food')
            
            if not self.reward_item and random.random() < 0.3:
                self.reward_item = Consumable(self._random_pos(), item_type='reward')

        elif self.reward_item and n_head == self.reward_item.pos:
            self.rewards += 5
            ate_food = True
            if self.sound_enabled and self.eat_sound: self.eat_sound.play()
            self.reward_item = None
        else:
            self.player.pop_tail()
            
        if self.reward_item and self.reward_item.timer <= 0:
            self.reward_item = None
                
        all_bodies = self._get_all_bodies()
        for e in self.enemies:
            e.direction = e.next_direction
            e_head = e.get_move(self.max_x, self.max_y, self.obstacles, all_bodies)
            if e_head != e.body[0]:
                e.move(e_head)
                e.pop_tail()
                e.set_direction((e_head[0]-e.body[1][0], e_head[1]-e.body[1][1]))
                if e_head in self.player.body:
                    self.die()
                    return
            
        self.update_ui()
        self.draw_elements()

    def update_ui(self):
        self.score_label.text = f"Score: {self.score}"
        self.rewards_label.text = f"Rewards: {self.rewards}"

    def draw_elements(self):
        self.game_ig.clear()
        theme = settings.THEMES[settings.current_theme]
        
        self.game_ig.add(Color(theme["obstacle"][0], theme["obstacle"][1], theme["obstacle"][2], 1))
        for obs in self.obstacles:
            self.game_ig.add(RoundedRectangle(pos=(obs[0]*self.block_size+dp(2), obs[1]*self.block_size+dp(2)),
                                              size=(self.block_size-dp(4), self.block_size-dp(4)), radius=[dp(4)]))
                                              
        self.food.draw_pulsing_food(self.game_ig, self.block_size)
        if self.reward_item:
            self.reward_item.draw_pulsing_food(self.game_ig, self.block_size)
            
        for e in self.enemies:
            e.draw(self.game_ig, self.block_size)
            
        self.player.draw(self.game_ig, self.block_size)

    def die(self):
        self.is_dead = True
        Clock.unschedule(self.update)
        if self.sound_enabled and self.die_sound: self.die_sound.play()
        
        if hasattr(self, 'player') and self.player: self.player.destroy()
        if hasattr(self, 'enemies'):
            for e in self.enemies: e.destroy()
        
        storage.save_score("Player", self.score + self.rewards)
        go_screen = self.manager.get_screen('gameover')
        go_screen.set_scores(self.score, self.rewards)
        self.manager.current = 'gameover'
        
    def on_leave(self):
        Clock.unschedule(self.update)

class GameOverScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.layout = BoxLayout(orientation='vertical', spacing=dp(10), padding=dp(50))
        self.add_widget(self.layout)
        
        self.title = Label(text="GAME OVER", font_size=dp(48), bold=True)
        self.score_label = Label(font_size=dp(24))
        self.layout.add_widget(self.title)
        self.layout.add_widget(self.score_label)
        
        self.btn_restart = Button(text="Play Again", font_size=dp(24), size_hint=(1, 0.2))
        self.btn_restart.bind(on_release=lambda x: setattr(self.manager, 'current', 'game'))
        self.layout.add_widget(self.btn_restart)
        
        self.btn_menu = Button(text="Main Menu", font_size=dp(24), size_hint=(1, 0.2))
        self.btn_menu.bind(on_release=lambda x: setattr(self.manager, 'current', 'start'))
        self.layout.add_widget(self.btn_menu)
        
    def set_scores(self, score, rewards):
        self.score_label.text = f"Final Score: {score}\nTotal Rewards: {rewards}\nHigh Score: {storage.get_high_score()}"
        
    def on_pre_enter(self, *args):
        theme = settings.THEMES[settings.current_theme]
        Window.clearcolor = theme["bg"]
        self.title.color = theme["food"]
        self.score_label.color = theme["text"]
        self.btn_restart.background_color = theme["btn_bg"]
        self.btn_menu.background_color = theme["btn_bg"]
