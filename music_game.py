import pygame
import csv
import os
import time
import tkinter as tk
from tkinter import filedialog, messagebox
from datetime import datetime

pygame.init()

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 608
FPS = 60
HIT_LINE_Y = SCREEN_HEIGHT - 50
FALL_DURATION = 0.5
NOTE_SPEED_PER_FRAME = (HIT_LINE_Y + 30) / (FALL_DURATION * FPS)
HIT_WINDOW = 100

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (128, 128, 128)
LIGHT_GRAY = (200, 200, 200)
DARK_GRAY = (64, 64, 64)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
PURPLE = (128, 0, 128)
CYAN = (0, 255, 255)
ORANGE = (255, 165, 0)
PINK = (255, 192, 203)

NOTE_COLORS = [RED, ORANGE, YELLOW, GREEN, CYAN, BLUE, PURPLE]

def get_chinese_font(size):
    font_names = ['simhei', 'microsoftyahei', 'msyh', 'simsun', 'pingfang', 'stkaiti']
    for name in font_names:
        try:
            return pygame.font.SysFont(name, size)
        except:
            continue
    try:
        return pygame.font.Font(pygame.font.get_default_font(), size)
    except:
        return pygame.font.Font(None, size)

FONT_LARGE = get_chinese_font(72)
FONT_MEDIUM = get_chinese_font(48)
FONT_SMALL = get_chinese_font(36)

TRACK_COUNT = 7
TRACK_WIDTH = SCREEN_WIDTH // TRACK_COUNT

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("音游+制谱")
clock = pygame.time.Clock()

class Button:
    def __init__(self, x, y, width, height, text, color=LIGHT_GRAY, hover_color=GRAY, text_color=BLACK):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.text_color = text_color
        self.is_hovered = False
    
    def draw(self, surface):
        color = self.hover_color if self.is_hovered else self.color
        pygame.draw.rect(surface, color, self.rect)
        pygame.draw.rect(surface, BLACK, self.rect, 2)
        
        text_surf = FONT_SMALL.render(self.text, True, self.text_color)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)
    
    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.is_hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                return True
        return False

class Note:
    def __init__(self, track, time):
        self.track = track
        self.time = time
        self.y = -30
        self.radius = 20
        self.hit = False
        self.missed = False
    
    def update(self):
        self.y += NOTE_SPEED_PER_FRAME
    
    def draw(self, surface):
        if self.hit or self.missed:
            return
        
        x = self.track * TRACK_WIDTH + TRACK_WIDTH // 2
        pygame.draw.circle(surface, NOTE_COLORS[self.track], (int(x), int(self.y)), self.radius)
        pygame.draw.circle(surface, BLACK, (int(x), int(self.y)), self.radius, 2)
    
    def check_hit(self, key_time):
        if self.hit or self.missed:
            return None
        
        hit_line_y = HIT_LINE_Y
        note_y = self.y
        
        if abs(note_y - hit_line_y) <= HIT_WINDOW:
            self.hit = True
            return "hit"
        return None
    
    def check_miss(self):
        if self.hit or self.missed:
            return False
        
        if self.y > HIT_LINE_Y + HIT_WINDOW:
            self.missed = True
            return True
        return False

def load_sheet(filepath):
    notes = []
    try:
        with open(filepath, 'r', newline='', encoding='utf-8') as f:
            reader = csv.reader(f)
            next(reader)
            for row in reader:
                if len(row) >= 2:
                    track = int(row[0]) - 1
                    time = float(row[1])
                    notes.append(Note(track, time))
    except Exception as e:
        print(f"Error loading sheet: {e}")
    return notes

def save_sheet(filepath, notes_data):
    try:
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['track', 'time'])
            for track, time in notes_data:
                writer.writerow([track + 1, time])
    except Exception as e:
        print(f"Error saving sheet: {e}")

def open_file_dialog():
    root = tk.Tk()
    root.withdraw()
    file_path = filedialog.askopenfilename(
        title="选择乐谱文件",
        filetypes=[("CSV文件", "*.csv"), ("所有文件", "*.*")]
    )
    return file_path

def save_file_dialog():
    root = tk.Tk()
    root.withdraw()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    default_name = f"乐谱_{timestamp}.csv"
    file_path = filedialog.asksaveasfilename(
        title="保存乐谱",
        defaultextension=".csv",
        initialfile=default_name,
        filetypes=[("CSV文件", "*.csv"), ("所有文件", "*.*")]
    )
    return file_path

def title_screen():
    buttons = [
        Button(SCREEN_WIDTH // 2 - 150, 150, 300, 60, "游玩乐谱", color=GREEN, hover_color=(0, 200, 0)),
        Button(SCREEN_WIDTH // 2 - 150, 250, 300, 60, "自制乐谱", color=BLUE, hover_color=(0, 0, 200)),
        Button(SCREEN_WIDTH // 2 - 150, 350, 300, 60, "退出程序", color=RED, hover_color=(200, 0, 0))
    ]
    
    running = True
    while running:
        screen.fill(WHITE)
        
        title_text = FONT_LARGE.render("音游+制谱", True, BLACK)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, 80))
        screen.blit(title_text, title_rect)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "exit"
            for i, button in enumerate(buttons):
                if button.handle_event(event):
                    if i == 0:
                        return "play"
                    elif i == 1:
                        return "create"
                    elif i == 2:
                        return "exit"
        
        for button in buttons:
            button.draw(screen)
        
        pygame.display.flip()
        clock.tick(FPS)
    
    return "exit"

def play_game():
    file_path = open_file_dialog()
    if not file_path:
        return
    
    notes_data = load_sheet(file_path)
    if not notes_data:
        return
    
    running = True
    game_start_time = pygame.time.get_ticks()
    score = 0
    active_notes = []
    notes_hit = []
    notes_spawned = set()
    
    feedback_texts = []
    feedback_timer = 0
    
    while running:
        clock.tick(FPS)
        current_time = (pygame.time.get_ticks() - game_start_time) / 1000.0
        
        for note in notes_data:
            note_id = id(note)
            if note.time <= current_time and note_id not in notes_spawned:
                notes_spawned.add(note_id)
                active_notes.append(note)
        
        for note in active_notes:
            note.update()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return
            elif event.type == pygame.KEYDOWN:
                if pygame.K_1 <= event.key <= pygame.K_7:
                    track = event.key - pygame.K_1
                    
                    for note in active_notes:
                        if note.track == track and not note.hit and not note.missed:
                            result = note.check_hit(current_time)
                            if result == "hit":
                                score += 1
                                feedback_texts = [("HIT!", SCREEN_WIDTH // 2, 100, GREEN)]
                                feedback_timer = 60
                                break
        
        for note in active_notes:
            if note.check_miss():
                score -= 1
                feedback_texts = [("MISS", SCREEN_WIDTH // 2, 100, RED)]
                feedback_timer = 60
        
        active_notes = [n for n in active_notes if not n.hit and not n.missed]
        
        screen.fill(WHITE)
        
        for i in range(TRACK_COUNT + 1):
            x = i * TRACK_WIDTH
            pygame.draw.line(screen, BLACK, (x, 0), (x, SCREEN_HEIGHT), 1)
        
        pygame.draw.line(screen, RED, (0, HIT_LINE_Y), (SCREEN_WIDTH, HIT_LINE_Y), 3)
        
        key_labels = ["1", "2", "3", "4", "5", "6", "7"]
        for i in range(TRACK_COUNT):
            label = FONT_SMALL.render(key_labels[i], True, BLACK)
            label_rect = label.get_rect(center=(i * TRACK_WIDTH + TRACK_WIDTH // 2, HIT_LINE_Y + 30))
            screen.blit(label, label_rect)
        
        for note in active_notes:
            note.draw(screen)
        
        score_text = FONT_MEDIUM.render(f"分数: {score}", True, BLACK)
        screen.blit(score_text, (20, 20))
        
        if feedback_timer > 0:
            for text, x, y, color in feedback_texts:
                feedback_surf = FONT_MEDIUM.render(text, True, color)
                feedback_rect = feedback_surf.get_rect(center=(x, y))
                screen.blit(feedback_surf, feedback_rect)
            feedback_timer -= 1
        else:
            feedback_texts = []
        
        all_notes_spawned = all(id(n) in notes_spawned for n in notes_data)
        all_notes_done = len(active_notes) == 0
        
        if all_notes_spawned and all_notes_done:
            running = False
        
        pygame.display.flip()
    
    show_score_screen(score)

def show_score_screen(score):
    running = True
    while running:
        screen.fill(WHITE)
        
        title_text = FONT_LARGE.render("游戏结束", True, BLACK)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, 150))
        screen.blit(title_text, title_rect)
        
        score_text = FONT_LARGE.render(f"最终分数: {score}", True, BLACK)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, 250))
        screen.blit(score_text, score_rect)
        
        instruction = FONT_SMALL.render("按任意键返回标题界面", True, GRAY)
        instruction_rect = instruction.get_rect(center=(SCREEN_WIDTH // 2, 400))
        screen.blit(instruction, instruction_rect)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return
            if event.type == pygame.KEYDOWN or event.type == pygame.MOUSEBUTTONDOWN:
                return
        
        pygame.display.flip()
        clock.tick(FPS)

def create_sheet():
    note_buttons = []
    note_names = ["Do", "Re", "Mi", "Fa", "Sol", "La", "Si"]
    button_width = 80
    button_height = 60
    total_width = TRACK_COUNT * button_width + (TRACK_COUNT - 1) * 20
    start_x = (SCREEN_WIDTH - total_width) // 2
    
    for i in range(TRACK_COUNT):
        x = start_x + i * (button_width + 20)
        button = Button(
            x, 100, button_width, button_height, 
            note_names[i], color=NOTE_COLORS[i], hover_color=GRAY, text_color=WHITE
        )
        note_buttons.append(button)
    
    record_button = Button(
        SCREEN_WIDTH // 2 - 100, 250, 200, 60,
        "开始录制", color=GREEN, hover_color=(0, 200, 0), text_color=WHITE
    )
    
    back_button = Button(
        SCREEN_WIDTH // 2 - 100, 450, 200, 60,
        "返回", color=GRAY, hover_color=DARK_GRAY, text_color=WHITE
    )
    
    is_recording = False
    recorded_notes = []
    recording_start_time = 0
    feedback_texts = []
    feedback_timer = 0
    
    running = True
    while running:
        screen.fill(WHITE)
        
        if is_recording:
            current_time = (pygame.time.get_ticks() - recording_start_time) / 1000.0
            time_text = FONT_MEDIUM.render(f"录制时间: {current_time:.2f}秒", True, RED)
            time_rect = time_text.get_rect(center=(SCREEN_WIDTH // 2, 50))
            screen.blit(time_text, time_rect)
            
            status_text = FONT_SMALL.render("正在录制... 点击按钮或按1-7键", True, BLACK)
            status_rect = status_text.get_rect(center=(SCREEN_WIDTH // 2, 350))
            screen.blit(status_text, status_rect)
            
            count_text = FONT_SMALL.render(f"已记录: {len(recorded_notes)} 个音符", True, BLACK)
            count_rect = count_text.get_rect(center=(SCREEN_WIDTH // 2, 400))
            screen.blit(count_text, count_rect)
        else:
            instruction_text = FONT_MEDIUM.render("自制乐谱模式", True, BLACK)
            instruction_rect = instruction_text.get_rect(center=(SCREEN_WIDTH // 2, 50))
            screen.blit(instruction_text, instruction_rect)
            
            hint_text = FONT_SMALL.render("点击音符按钮或按1-7键录制", True, GRAY)
            hint_rect = hint_text.get_rect(center=(SCREEN_WIDTH // 2, 350))
            screen.blit(hint_text, hint_rect)
        
        for button in note_buttons:
            button.draw(screen)
        
        record_button.draw(screen)
        back_button.draw(screen)
        
        if feedback_timer > 0:
            for text, x, y, color in feedback_texts:
                feedback_surf = FONT_SMALL.render(text, True, color)
                feedback_rect = feedback_surf.get_rect(center=(x, y))
                screen.blit(feedback_surf, feedback_rect)
            feedback_timer -= 1
        else:
            feedback_texts = []
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return
            
            if back_button.handle_event(event):
                if is_recording:
                    record_button.text = "开始录制"
                    record_button.color = GREEN
                    record_button.hover_color = (0, 200, 0)
                    is_recording = False
                    recorded_notes = []
                else:
                    return
            
            if record_button.handle_event(event):
                if not is_recording:
                    is_recording = True
                    recording_start_time = pygame.time.get_ticks()
                    recorded_notes = []
                    record_button.text = "结束并保存"
                    record_button.color = RED
                    record_button.hover_color = (200, 0, 0)
                else:
                    is_recording = False
                    if recorded_notes:
                        save_path = save_file_dialog()
                        if save_path:
                            save_sheet(save_path, recorded_notes)
                            feedback_texts = [("乐谱已保存!", SCREEN_WIDTH // 2, 300, GREEN)]
                            feedback_timer = 120
                    else:
                        feedback_texts = [("没有录制任何音符", SCREEN_WIDTH // 2, 300, RED)]
                        feedback_timer = 120
                    
                    record_button.text = "开始录制"
                    record_button.color = GREEN
                    record_button.hover_color = (0, 200, 0)
            
            if is_recording:
                for i, button in enumerate(note_buttons):
                    if button.handle_event(event):
                        current_time = (pygame.time.get_ticks() - recording_start_time) / 1000.0
                        spawn_time = current_time - 0.5
                        if spawn_time < 0:
                            spawn_time = 0
                        recorded_notes.append((i, spawn_time))
                        feedback_texts = [(f"{note_names[i]}", SCREEN_WIDTH // 2, 300, NOTE_COLORS[i])]
                        feedback_timer = 30
                
                if event.type == pygame.KEYDOWN:
                    if pygame.K_1 <= event.key <= pygame.K_7:
                        track = event.key - pygame.K_1
                        current_time = (pygame.time.get_ticks() - recording_start_time) / 1000.0
                        spawn_time = current_time - 0.5
                        if spawn_time < 0:
                            spawn_time = 0
                        recorded_notes.append((track, spawn_time))
                        feedback_texts = [(f"{note_names[track]}", SCREEN_WIDTH // 2, 300, NOTE_COLORS[track])]
                        feedback_timer = 30
        
        pygame.display.flip()
        clock.tick(FPS)

def main():
    current_screen = "title"
    
    while current_screen != "exit":
        if current_screen == "title":
            current_screen = title_screen()
        elif current_screen == "play":
            play_game()
            current_screen = "title"
        elif current_screen == "create":
            create_sheet()
            current_screen = "title"
    
    pygame.quit()

if __name__ == "__main__":
    main()
