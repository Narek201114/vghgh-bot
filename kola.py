import serial
import pygame
import sys
import math

# Arduino կարգավորում
arduino_port = 'COM5'
baud_rate = 9600
try:
    ser = serial.Serial(arduino_port, baud_rate, timeout=0.01)
    print("Արդուինոն միացված է։ Տանկերի մարտը սկսվում է։")
except Exception as e:
    print(f"Սխալ: {e}")
    sys.exit()

pygame.init()
WIDTH, HEIGHT = 600, 500
win = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("2 Player Tank Battle")
clock = pygame.time.Clock()

# Տանկերի սկզբնական դիրքեր [x, y, angle]
tank1 = [100, 250, 0]   # Կապույտ տանկ
tank2 = [500, 250, 180] # Կարմիր տանկ
speed = 3

bullets = [] # [[x, y, dx, dy, team]] -> 0 կապույտ, 1 կարմիր
shoot_cooldown1 = 0
shoot_cooldown2 = 0

while True:
    win.fill((30, 30, 30)) # Մուգ ֆոն
    
    # Կարդում ենք տվյալները
    last_line = None
    while ser.in_waiting > 0:
        last_line = ser.readline()
        
    if last_line:
        try:
            line = last_line.decode('utf-8', errors='ignore').strip()
            if "|" in line:
                p1, p2 = line.split("|")
                parts1 = [int(x) for x in p1.split(",")]
                parts2 = [int(x) for x in p2.split(",")]
                
                # ՋՈՅՍՏԻԿ 1 (Կապույտ տանկ)
                if len(parts1) == 3:
                    y1, x1, sw1 = parts1 # Շրջված առանցքներ
                    if x1 < 200: tank1[0] -= speed; tank1[2] = 180  # Ձախ
                    elif x1 > 800: tank1[0] += speed; tank1[2] = 0   # Աջ
                    elif y1 < 200: tank1[1] -= speed; tank1[2] = 90  # Վերև
                    elif y1 > 800: tank1[1] += speed; tank1[2] = 270 # Ներքև
                    
                    if sw1 == 0 and shoot_cooldown1 == 0: # Կրակոց
                        rad = math.radians(tank1[2])
                        bullets.append([tank1[0], tank1[1], math.cos(rad)*6, -math.sin(rad)*6, 0])
                        shoot_cooldown1 = 10

                # ՋՈՅՍՏԻԿ 2 (Կարմիր տանկ)
                if len(parts2) == 3:
                    y2, x2, sw2 = parts2
                    if x2 < 200: tank2[0] -= speed; tank2[2] = 180
                    elif x2 > 800: tank2[0] += speed; tank2[2] = 0
                    elif y2 < 200: tank2[1] -= speed; tank2[2] = 90
                    elif y2 > 800: tank2[1] += speed; tank2[2] = 270
                    
                    if sw2 == 0 and shoot_cooldown2 == 0:
                        rad = math.radians(tank2[2])
                        bullets.append([tank2[0], tank2[1], math.cos(rad)*6, -math.sin(rad)*6, 1])
                        shoot_cooldown2 = 10
        except:
            pass

    if shoot_cooldown1 > 0: shoot_cooldown1 -= 1
    if shoot_cooldown2 > 0: shoot_cooldown2 -= 1

    # Փակելու ստուգում
    for event in pygame.event.get():
        if event.type == pygame.QUIT: pygame.quit(); sys.exit()

    # Գնդակների շարժ ու բախում
    for b in bullets[:]:
        b[0] += b[2]
        b[1] += b[3]
        # Ջնջում ենք էկրանից դուրս գալիս
        if b[0] < 0 or b[0] > WIDTH or b[1] < 0 or b[1] > HEIGHT:
            bullets.remove(b)
            continue
        
        # Բախում տանկերին
        if b[4] == 1 and math.hypot(b[0]-tank1[0], b[1]-tank1[1]) < 20: # Կարմիրը խփեց Կապույտին
            tank1 = [100, 250, 0]; bullets.remove(b)
        elif b[4] == 0 and math.hypot(b[0]-tank2[0], b[1]-tank2[1]) < 20: # Կապույտը խփեց Կարմիրին
            tank2 = [500, 250, 180]; bullets.remove(b)

    # ՆԿԱՐՉՈՒԹՅՈՒՆ
    # Կապույտ տանկ
    pygame.draw.circle(win, (0, 100, 255), (int(tank1[0]), int(tank1[1])), 15)
    rad1 = math.radians(tank1[2])
    pygame.draw.line(win, (255, 255, 255), (tank1[0], tank1[1]), (tank1[0]+math.cos(rad1)*22, tank1[1]-math.sin(rad1)*22), 4)

    # Կարմիր տանկ
    pygame.draw.circle(win, (255, 50, 50), (int(tank2[0]), int(tank2[1])), 15)
    rad2 = math.radians(tank2[2])
    pygame.draw.line(win, (255, 255, 255), (tank2[0], tank2[1]), (tank2[0]+math.cos(rad2)*22, tank2[1]-math.sin(rad2)*22), 4)

    # Գնդակներ
    for b in bullets:
        color = (0, 255, 255) if b[4] == 0 else (255, 255, 0)
        pygame.draw.circle(win, color, (int(b[0]), int(b[1])), 4)

    pygame.display.update()
    clock.tick(30)