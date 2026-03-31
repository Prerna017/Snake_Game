from kivy.graphics import Color, RoundedRectangle, Ellipse, Rectangle
from kivy.metrics import dp
from kivy.clock import Clock
import random
import math
import settings

class Snake:
    def __init__(self, start_pos, is_enemy=False, color=(0.1, 0.4, 0.9)):
        self.body = [start_pos, (start_pos[0]-1, start_pos[1]), (start_pos[0]-2, start_pos[1])]
        self.direction = (1, 0)
        self.next_direction = (1, 0)
        self.is_enemy = is_enemy
        self.color = color
        self.blink = False
        self._blink_event = None
        self._blink_event = Clock.schedule_interval(self.start_blink, random.uniform(3.0, 6.0))

    def start_blink(self, dt):
        self.blink = True
        Clock.schedule_once(self.stop_blink, 0.15)
        
    def stop_blink(self, dt):
        self.blink = False

    def destroy(self):
        if self._blink_event:
            self._blink_event.cancel()

    def move(self, new_head):
        self.body.insert(0, new_head)

    def pop_tail(self):
        self.body.pop()

    def set_direction(self, new_dir):
        if (new_dir[0] * -1, new_dir[1] * -1) != self.direction:
            self.next_direction = new_dir

    def draw_glow_trail(self, ig, block_size):
        length = len(self.body)
        for i, part in enumerate(self.body):
            if i == 0: continue
            fade = 0.3 * (1.0 - i / max(1, length - 1))
            ig.add(Color(self.color[0], self.color[1], self.color[2], fade))
            offset = dp(6)
            ig.add(Ellipse(pos=(part[0]*block_size - offset, part[1]*block_size - offset),
                           size=(block_size + offset*2, block_size + offset*2)))

    def draw_gradient_body(self, ig, block_size):
        length = len(self.body)
        for i, part in enumerate(self.body):
            if i == 0: continue
            ratio = i / max(1, length - 1)
            r = self.color[0] * (1.0 - ratio*0.6)
            g = self.color[1] * (1.0 - ratio*0.6)
            b = self.color[2] * (1.0 - ratio*0.6)
            
            ig.add(Color(r, g, b, 1))
            ig.add(RoundedRectangle(pos=(part[0]*block_size + dp(2), part[1]*block_size + dp(2)),
                                    size=(block_size - dp(4), block_size - dp(4)),
                                    radius=[dp(12)]))

    def draw_head_eyes(self, ig, block_size):
        head = self.body[0]
        dx, dy = self.direction
        if dx == 0 and dy == 0: dx, dy = 1, 0
        
        ig.add(Color(min(1., self.color[0]*1.2), min(1., self.color[1]*1.2), min(1., self.color[2]*1.2), 1))
        ig.add(RoundedRectangle(pos=(head[0]*block_size, head[1]*block_size),
                                size=(block_size, block_size), radius=[dp(8)]))
        
        if dx == 1: str_dir = 'right'
        elif dx == -1: str_dir = 'left'
        elif dy == 1: str_dir = 'up'
        else: str_dir = 'down'
        
        cx = head[0] * block_size + block_size / 2.0
        cy = head[1] * block_size + block_size / 2.0
        
        offsets = {
            'right': [(0.25, 0.25), (0.25, -0.25)],
            'left':  [(-0.25, 0.25), (-0.25, -0.25)],
            'up':    [(-0.2, 0.3),  (0.2, 0.3)],
            'down':  [(-0.2, -0.3), (0.2, -0.3)],
        }
        eye_pos = offsets.get(str_dir, offsets['right'])
        
        for (ox, oy) in eye_pos:
            ex = cx + ox * block_size
            ey = cy + oy * block_size
            eye_r = block_size * 0.22
            pupil_r = block_size * 0.03 if self.blink else block_size * 0.12

            ig.add(Color(1, 1, 1, 1))
            ig.add(Ellipse(pos=(ex - eye_r, ey - eye_r), size=(eye_r*2, eye_r*2)))
            
            ig.add(Color(0, 0.1, 0, 1))
            p_dx, p_dy = dx * dp(1.5), dy * dp(1.5)
            ig.add(Ellipse(pos=(ex - pupil_r + p_dx, ey - pupil_r + p_dy), size=(pupil_r*2, pupil_r*2)))
            
            ig.add(Color(1, 1, 1, 0.9))
            ig.add(Ellipse(pos=(ex + eye_r*0.2, ey + eye_r*0.2), size=(eye_r*0.35, eye_r*0.35)))

    def draw(self, ig, block_size):
        if not self.is_enemy:
            self.draw_glow_trail(ig, block_size)
        self.draw_gradient_body(ig, block_size)
        self.draw_head_eyes(ig, block_size)

class EnemySnake(Snake):
    def __init__(self, start_pos, color):
        super().__init__(start_pos, is_enemy=True, color=color)

    def get_move(self, max_x, max_y, obstacles, all_bodies):
        head = self.body[0]
        possible_moves = [(0, 1), (0, -1), (1, 0), (-1, 0)]
        
        forward = self.direction
        forward_move = (head[0] + forward[0], head[1] + forward[1])
        valid_moves = []
        
        for dx, dy in possible_moves:
            if dx == -self.direction[0] and dy == -self.direction[1]:
                continue
                
            nx, ny = head[0] + dx, head[1] + dy
            if (0 <= nx <= max_x and 0 <= ny <= max_y and
                (nx, ny) not in obstacles and
                (nx, ny) not in all_bodies):
                valid_moves.append((nx, ny))
                
        if not valid_moves:
            return head
            
        if forward_move in valid_moves and random.random() < 0.8:
            return forward_move
            
        return random.choice(valid_moves)

class Consumable:
    def __init__(self, pos, item_type='food'):
        self.pos = pos
        self.type = item_type
        self.timer = 60 if item_type in ('reward', 'antigravity') else -1
        self.time_alive = 0.0

    def tick(self, dt=0.1):
        self.time_alive += dt
        if self.type in ('reward', 'antigravity'):
            self.timer -= 1

    def draw_pulsing_food(self, ig, block_size):
        pulse_scale = 1.0 + 0.2 * math.sin(self.time_alive * 5.0)
        
        if self.type == 'antigravity':
            c = (0.8, 0.2, 0.8, 1)
        elif self.type == 'reward':
            c = (0, 0.6, 1, 1)
        else:
            c = (1, 0, 0, 1)
            
        base_radius = (block_size / 2.0) * 0.8
        current_radius = base_radius * pulse_scale
        
        fade = 1.0
        if self.type in ('reward', 'antigravity'):
            fade = max(0, min(1.0, self.timer / 20.0))
            
        ig.add(Color(c[0], c[1], c[2], fade))
        cx = self.pos[0] * block_size + block_size / 2.0
        cy = self.pos[1] * block_size + block_size / 2.0
        ig.add(Ellipse(pos=(cx - current_radius, cy - current_radius), size=(current_radius*2, current_radius*2)))
