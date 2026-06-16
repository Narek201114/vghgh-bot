import serial
import pygame
import sys
import random

# Arduino-ի կարգավորումներ
arduino_port = 'COM5' 
baud_rate = 9600

try:
    ser = serial.Serial(arduino_port, baud_rate, timeout=0.01)
    print(f"Միացավ {arduino_port}-ին։ Խաղը պատրաստ է։")
except Exception as e:
    print(f"Չհաջողվեց միանալ Arduino-ին: {e}")
    sys.exit()

# Խաղի կարգավորումներ (Pygame)
pygame.init()
WIDTH, HEIGHT = 400, 400
win = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Direct Joystick Snake")
clock = pygame.time.Clock()

GRID_SIZE = 20
snake = [[160, 160], [140, 160], [120, 160]]
dx, dy = GRID_SIZE, 0 
apple = [320, 320]
score = 0

def spawn_apple():
    return [random.randint(0, (WIDTH-GRID_SIZE)//GRID_SIZE) * GRID_SIZE,
            random.randint(0, (HEIGHT-GRID_SIZE)//GRID_SIZE) * GRID_SIZE]

# Խաղի հիմնական ցիկլը
while True:
    win.fill((0, 0, 0)) 
    
    # Մաքրում ենք հերթը (Buffer) և վերցնում ենք ՄԻԱՅՆ ԱՄԵՆԱՎԵՐՋԻՆ տվյալը
    last_line = None
    while ser.in_waiting > 0:
        last_line = ser.readline()
    
    if last_line:
        try:
            line = last_line.decode('utf-8', errors='ignore').strip()
            line = ''.join(c for c in line if c.isdigit() or c == ',')
            parts = line.split(",")
            
            if len(parts) == 2:
                yVal = int(parts[0])  
                xVal = int(parts[1])  
                
                # 🔥 Աջն ու ձախը փոխված են այստեղ
                if xVal > 900 and dx == 0:    # Ձախ (նախկինում xVal < 150 էր)
                    dx, dy = -GRID_SIZE, 0
                elif xVal < 150 and dx == 0:  # Աջ (նախկինում xVal > 900 էր)
                    dx, dy = GRID_SIZE, 0
                elif yVal < 150 and dy == 0:  # Վերև
                    dx, dy = 0, -GRID_SIZE
                elif yVal > 900 and dy == 0:  # Ներքև
                    dx, dy = 0, GRID_SIZE
        except:
            pass

    # Պատուհանը փակելու ստուգում
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

    # Օձի շարժումը
    new_head = [snake[0][0] + dx, snake[0][1] + dy]
    
    # Պատերի միջով անցում
    if new_head[0] < 0: new_head[0] = WIDTH - GRID_SIZE
    elif new_head[0] >= WIDTH: new_head[0] = 0
    if new_head[1] < 0: new_head[1] = HEIGHT - GRID_SIZE
    elif new_head[1] >= HEIGHT: new_head[1] = 0
    
    snake.insert(0, new_head)

    # Խնձորն ուտելու ստուգում
    if snake[0] == apple:
        apple = spawn_apple()
        score += 1
    else:
        snake.pop()

    # Ինքն իրեն կպնելու ստուգում (Պարտություն)
    if snake[0] in snake[1:]:
        snake = [[160, 160], [140, 160], [120, 160]]
        dx, dy = GRID_SIZE, 0
        score = 0

    # Նկարում ենք կարմիր խնձորը
    pygame.draw.rect(win, (255, 51, 51), (apple[0], apple[1], GRID_SIZE-1, GRID_SIZE-1))
    
    # Նկարում ենք կանաչ օձին
    for segment in snake:
        pygame.draw.rect(win, (76, 175, 80), (segment[0], segment[1], GRID_SIZE-1, GRID_SIZE-1))

    pygame.display.update()
    clock.tick(10)