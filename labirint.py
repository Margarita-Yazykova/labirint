import pygame
import sys
import tkinter as tk
from tkinter import messagebox
import random
import os

def okno_soobshenei(message, msg_type="info"):
    root = tk.Tk()
    root.withdraw()
    if msg_type == "info":
        messagebox.showinfo("Сообщение", message)
    elif msg_type == "error":
        messagebox.showerror("Сообщение", message)
    root.destroy()

CELL_SIZE = 40
GRID_ROWS, GRID_COLUMNS = 10, 10
BUTTON_HEIGHT = 22
BUTTON_WIDTH = 60
BUTTON_PADDING = 6
LINE_THICKNESS = 4
THIN_GRID_COLOR = (200, 200, 200)

WINDOW_WIDTH = CELL_SIZE * GRID_COLUMNS
WINDOW_HEIGHT = CELL_SIZE * GRID_ROWS + BUTTON_HEIGHT + 3 * BUTTON_PADDING

COLOR_BG = (30, 30, 30)
COLOR_CELL = (240, 240, 240)
COLOR_LINE = (0, 0, 0)
COLOR_START = (0, 200, 0)
COLOR_GOAL = (255, 0, 0)
COLOR_BUTTON = (60, 60, 60)
COLOR_BUTTON_ACTIVE = (120, 120, 180)
COLOR_TEXT = (255, 255, 255)

pygame.init()
screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
pygame.display.set_caption("Прохождение лабиринта")
clock = pygame.time.Clock()

def load_bug_image():
    try:
        bug_image = pygame.image.load("bug.png")
        bug_image = pygame.transform.scale(bug_image, (CELL_SIZE, CELL_SIZE))
        return bug_image
    except Exception as e:
        error_msg = f"Файл bug.png не найден!\n\nПоместите файл bug.png в папку с программой.\nОшибка: {str(e)}"
        okno_soobshenei(error_msg, "error")
        pygame.quit()
        sys.exit()

bug_sprite = load_bug_image()

walls = {
    (r, c): {"top": False, "bottom": False, "left": False, "right": False}
    for r in range(GRID_ROWS)
    for c in range(GRID_COLUMNS)
}

start_cell = (GRID_ROWS - 1, 1)
goal_cell = (0, GRID_COLUMNS - 2)
current_mode = None

NUM_BUTTONS = 5
TOTAL_BUTTON_WIDTH = BUTTON_WIDTH * NUM_BUTTONS + BUTTON_PADDING * (NUM_BUTTONS - 1)
BUTTON_START_X = (WINDOW_WIDTH - TOTAL_BUTTON_WIDTH) // 2
BUTTON_Y_POS = GRID_ROWS * CELL_SIZE + 2 * BUTTON_PADDING

button_start_rect = pygame.Rect(BUTTON_START_X, BUTTON_Y_POS, BUTTON_WIDTH, BUTTON_HEIGHT)
button_goal_rect = pygame.Rect(BUTTON_START_X + (BUTTON_WIDTH + BUTTON_PADDING), BUTTON_Y_POS, BUTTON_WIDTH, BUTTON_HEIGHT)
button_run_rect = pygame.Rect(BUTTON_START_X + 2 * (BUTTON_WIDTH + BUTTON_PADDING), BUTTON_Y_POS, BUTTON_WIDTH, BUTTON_HEIGHT)
button_reset_rect = pygame.Rect(BUTTON_START_X + 3 * (BUTTON_WIDTH + BUTTON_PADDING), BUTTON_Y_POS, BUTTON_WIDTH, BUTTON_HEIGHT)
button_random_rect = pygame.Rect(BUTTON_START_X + 4 * (BUTTON_WIDTH + BUTTON_PADDING), BUTTON_Y_POS, BUTTON_WIDTH, BUTTON_HEIGHT)

def otrisovka_knopki(rect, text, is_active=False):
    color = COLOR_BUTTON_ACTIVE if is_active else COLOR_BUTTON
    pygame.draw.rect(screen, color, rect, border_radius=8)

    font_size = 12
    button_font = pygame.font.SysFont("arial", font_size, bold=True)
    label = button_font.render(text, True, COLOR_TEXT)
    while label.get_width() > rect.width - 4 and font_size > 6:
        font_size -= 1
        button_font = pygame.font.SysFont("arial", font_size, bold=True)
        label = button_font.render(text, True, COLOR_TEXT)

    screen.blit(label, (rect.x + (rect.width - label.get_width()) // 2,
                        rect.y + (rect.height - label.get_height()) // 2))

def otrisovka_polay_and_guka(bug_pos=None):
    screen.fill(COLOR_BG)
    for row in range(GRID_ROWS):
        for col in range(GRID_COLUMNS):
            x, y = col * CELL_SIZE, row * CELL_SIZE
            rect = pygame.Rect(x, y, CELL_SIZE, CELL_SIZE)
            color = COLOR_CELL
            if (row, col) == start_cell:
                color = COLOR_START
            elif (row, col) == goal_cell:
                color = COLOR_GOAL
            pygame.draw.rect(screen, color, rect)

    for r in range(GRID_ROWS + 1):
        pygame.draw.line(screen, THIN_GRID_COLOR, (0, r * CELL_SIZE), (WINDOW_WIDTH, r * CELL_SIZE), 1)
    for c in range(GRID_COLUMNS + 1):
        pygame.draw.line(screen, THIN_GRID_COLOR, (c * CELL_SIZE, 0), (c * CELL_SIZE, GRID_ROWS * CELL_SIZE), 1)

    for (row, col), cell_walls in walls.items():
        x, y = col * CELL_SIZE, row * CELL_SIZE
        if cell_walls["top"]:
            pygame.draw.line(screen, COLOR_LINE, (x, y), (x + CELL_SIZE, y), LINE_THICKNESS)
        if cell_walls["bottom"]:
            pygame.draw.line(screen, COLOR_LINE, (x, y + CELL_SIZE), (x + CELL_SIZE, y + CELL_SIZE), LINE_THICKNESS)
        if cell_walls["left"]:
            pygame.draw.line(screen, COLOR_LINE, (x, y), (x, y + CELL_SIZE), LINE_THICKNESS)
        if cell_walls["right"]:
            pygame.draw.line(screen, COLOR_LINE, (x + CELL_SIZE, y), (x + CELL_SIZE, y + CELL_SIZE), LINE_THICKNESS)

    otrisovka_knopki(button_start_rect, "Начало", current_mode=="start")
    otrisovka_knopki(button_goal_rect, "Конец", current_mode=="goal")
    otrisovka_knopki(button_run_rect, "Старт")
    otrisovka_knopki(button_reset_rect, "Сброс")
    otrisovka_knopki(button_random_rect, "Стены")

    if bug_pos:
        screen.blit(bug_sprite, (bug_pos[0]-bug_sprite.get_width()//2, bug_pos[1]-bug_sprite.get_height()//2))

    pygame.display.flip()

def otrisovka_kletok(row, col):
    if not walls[(row, col)]["top"] and row > 0 and not walls[(row-1, col)]["bottom"]:
        yield (row-1, col)
    if not walls[(row, col)]["bottom"] and row < GRID_ROWS-1 and not walls[(row+1, col)]["top"]:
        yield (row+1, col)
    if not walls[(row, col)]["left"] and col > 0 and not walls[(row, col-1)]["right"]:
        yield (row, col-1)
    if not walls[(row, col)]["right"] and col < GRID_COLUMNS-1 and not walls[(row, col+1)]["left"]:
        yield (row, col+1)

def poisk_puti(start, goal):
    stack = [start]
    visited = set()
    parent = {}
    while stack:
        current = stack.pop()
        if current == goal:
            path = []
            while current != start:
                path.append(current)
                current = parent[current]
            path.append(start)
            path.reverse()
            return path
        if current in visited:
            continue
        visited.add(current)
        for neighbor in otrisovka_kletok(*current):
            if neighbor not in visited:
                parent[neighbor] = current
                stack.append(neighbor)
    return None

def animaciya_guka(path_cells, speed=4):
    for i in range(len(path_cells)-1):
        start = path_cells[i]
        end = path_cells[i+1]
        start_x = start[1]*CELL_SIZE + CELL_SIZE//2
        start_y = start[0]*CELL_SIZE + CELL_SIZE//2
        end_x = end[1]*CELL_SIZE + CELL_SIZE//2
        end_y = end[0]*CELL_SIZE + CELL_SIZE//2
        steps = max(abs(end_x-start_x), abs(end_y-start_y)) // speed
        for step in range(1, steps+1):
            pos_x = start_x + (end_x-start_x)*step/steps
            pos_y = start_y + (end_y-start_y)*step/steps
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
            otrisovka_polay_and_guka(bug_pos=(pos_x, pos_y))
            clock.tick(60)

def upravlenie_clickami(x, y):
    col, row = x // CELL_SIZE, y // CELL_SIZE
    if not (0 <= row < GRID_ROWS and 0 <= col < GRID_COLUMNS):
        return
    margin = 6
    x_off, y_off = x % CELL_SIZE, y % CELL_SIZE
    if y_off < margin and row>0:
        new_state = not walls[(row,col)]["top"]
        walls[(row,col)]["top"] = new_state
        walls[(row-1,col)]["bottom"] = new_state
    elif y_off > CELL_SIZE-margin and row<GRID_ROWS-1:
        new_state = not walls[(row,col)]["bottom"]
        walls[(row,col)]["bottom"] = new_state
        walls[(row+1,col)]["top"] = new_state
    elif x_off < margin and col>0:
        new_state = not walls[(row,col)]["left"]
        walls[(row,col)]["left"] = new_state
        walls[(row,col-1)]["right"] = new_state
    elif x_off > CELL_SIZE-margin and col<GRID_COLUMNS-1:
        new_state = not walls[(row,col)]["right"]
        walls[(row,col)]["right"] = new_state
        walls[(row,col+1)]["left"] = new_state

def generaciya_sten(density=0.3):
    for (row, col) in walls:
        for side in ["top","bottom","left","right"]:
            walls[(row,col)][side] = random.random() < density
    for row in range(GRID_ROWS):
        for col in range(GRID_COLUMNS):
            if row>0:
                walls[(row,col)]["top"] |= walls[(row-1,col)]["bottom"]
                walls[(row-1,col)]["bottom"] = walls[(row,col)]["top"]
            if col>0:
                walls[(row,col)]["left"] |= walls[(row,col-1)]["right"]
                walls[(row,col-1)]["right"] = walls[(row,col)]["left"]

running = True
while running:
    otrisovka_polay_and_guka()
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.MOUSEBUTTONDOWN:
            x, y = pygame.mouse.get_pos()
            if button_start_rect.collidepoint(x, y):
                current_mode = "start"
            elif button_goal_rect.collidepoint(x, y):
                current_mode = "goal"
            elif button_run_rect.collidepoint(x, y):
                path = poisk_puti(start_cell, goal_cell)
                if path:
                    animaciya_guka(path)
                    okno_soobshenei("Путь найден!", "info")
                else:
                    okno_soobshenei("Пути нет!", "error")
            elif button_reset_rect.collidepoint(x, y):
                for k in walls:
                    walls[k] = {"top":False,"bottom":False,"left":False,"right":False}
            elif button_random_rect.collidepoint(x, y):
                generaciya_sten(density=0.3)
            else:
                if y<GRID_ROWS*CELL_SIZE:
                    col,row = x//CELL_SIZE, y//CELL_SIZE
                    if current_mode=="start":
                        start_cell = (row,col)
                        current_mode = None
                    elif current_mode=="goal":
                        goal_cell = (row,col)
                        current_mode = None
                    else:
                        upravlenie_clickami(x,y)
    clock.tick(30)

pygame.quit()
sys.exit()
