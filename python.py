import serial
import pygame
import sys
import random

# Arduino-ի կարգավորումներ
arduino_port = 'COM5' 
baud_rate = 9600

try:
    ser = serial.Serial(arduino_port, baud_rate, timeout=0.01)
    print(f"Միացավ {arduino_port}-ին։ Flappy Bird-ը պատրաստ է։")
except Exception as e:
    print(f"Չհաջողվեց միանալ Arduino-ին: {e}")
    sys.exit()

# Խաղի կարգավորումներ (Pygame)
pygame.init()
WIDTH, HEIGHT = 400, 500
win = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Flappy Bird (Arduino)")
clock = pygame.time.Clock()

# Թռչնակի փոփոխականներ
bird_y = 250
bird_velocity = 0
GRAVITY = 0.5
JUMP_STRENGTH = -8

# Խողովակների փոփոխականներ
pipe_x = WIDTH
pipe_gap = 130
pipe_width = 60
pipe_height = random.randint(100, 300)
pipe_speed = 4

score = 0
font = pygame.font.SysFont("Arial", 24)

def reset_game():
    global bird_y, bird_velocity, pipe_x, pipe_height, score
    bird_y = 250
    bird_velocity = 0
    pipe_x = WIDTH
    pipe_height = random.randint(100, 300)
    score = 0

# Խաղի հիմնական ցիկլը
while True:
    win.fill((135, 206, 235)) # Երկնագույն ֆոն
    
    # Կարդում ենք Arduino-ն
    if ser.in_waiting > 0:
        raw_data = ser.readline()
        line = raw_data.decode('utf-8', errors='ignore').strip()
        if "JUMP" in line:
            bird_velocity = JUMP_STRENGTH

    # Ստեղնաշարի ստուգում (Space-ով էլ է թռնում)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                bird_velocity = JUMP_STRENGTH

    # Ֆիզիկա (Թռչնակի շարժում)
    bird_velocity += GRAVITY
    bird_y += bird_velocity

    # Խողովակի շարժում
    pipe_x -= pipe_speed
    if pipe_x < -pipe_width:
        pipe_x = WIDTH
        pipe_height = random.randint(100, 300)
        score += 1

    # Նկարում ենք խողովակները (Կանաչ)
    # Վերևի խողովակ
    pygame.draw.rect(win, (34, 139, 34), (pipe_x, 0, pipe_width, pipe_height))
    # Ներքևի խողովակ
    pygame.draw.rect(win, (34, 139, 34), (pipe_x, pipe_height + pipe_gap, pipe_width, HEIGHT - (pipe_height + pipe_gap)))

    # Նկարում ենք թռչնակին (Դեղին շրջան)
    pygame.draw.circle(win, (255, 215, 0), (70, int(bird_y)), 15)

    # Պարտության ստուգում (Բախում խողովակներին կամ գետնին)
    if bird_y > HEIGHT or bird_y < 0:
        reset_game()

    if 55 < pipe_x < 85: # Եթե թռչնակը խողովակի գծի վրա է
        if bird_y - 15 < pipe_height or bird_y + 15 > pipe_height + pipe_gap:
            reset_game()

    # Հաշվի ցուցադրում
    score_txt = font.render(f"Score: {score}", True, (255, 255, 255))
    win.blit(score_txt, (10, 10))

    pygame.display.update()
    clock.tick(30) # 30 կադր/վայրկյանում ավելի սահուն է Flappy Bird-ի համար