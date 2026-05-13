import pygame
import sys
import math

pygame.init()

WIDTH, HEIGHT = 1920, 1080
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Race day")

clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 48)
big_font = pygame.font.SysFont(None, 90)

# Player
x = 400
y = 300
size = 50

car = pygame.image.load("CAR2.png").convert_alpha()
car = pygame.transform.scale(car, (80, 50))

finish_flag = pygame.image.load("finish.png").convert_alpha()

velocity_x = 0
velocity_y = 0

angle = 0
rotation_speed = 3.3

acceleration = 0.8
friction = 0.95
gravity = 0.35
jump_strength = -12

on_ground = False
crashed = False
finished = False

# Terrain settings
terrain_offset = 0
prev_ground_y = -2

# Car dimensions
car_width = 80
car_height = 50

#  Distance system
start_offset = 0
finish_distance = 8000  

# Game state 
game_started = True
start_time = pygame.time.get_ticks()

# Timer system
race_start_time = start_time + 3000  
finish_time = None

# Clouds
clouds = [
    {"x": 200, "y": 150, "speed": 0.2},
    {"x": 600, "y": 100, "speed": 0.15},
    {"x": 1200, "y": 180, "speed": 0.25},
    {"x": 1600, "y": 120, "speed": 0.18},
]

# Terrain function
def get_ground_y(x_pos):
    return (
        400
        + math.sin(x_pos * 0.01) * 80
        + math.sin(x_pos * 0.02) * 40
        + math.sin(x_pos * 0.005) * 60
    )

# Reset
def reset():
    global x, y, velocity_x, velocity_y, angle, terrain_offset, on_ground, crashed, finished, start_offset, start_time, race_start_time, finish_time
    x = 400
    y = 600
    velocity_x = 0
    velocity_y = 0
    angle = 0
    terrain_offset = 0
    start_offset = 0
    on_ground = False
    crashed = False
    finished = False
    start_time = pygame.time.get_ticks()
    race_start_time = start_time + 3000
    finish_time = None

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    screen.fill((135, 206, 235))  

    # Draw clouds 
    for cloud in clouds:
        cloud["x"] -= velocity_x * cloud["speed"]

        # loop clouds
        if cloud["x"] < -100:
            cloud["x"] = WIDTH + 100

        pygame.draw.ellipse(screen, (255, 255, 255), (cloud["x"], cloud["y"], 120, 60))
        pygame.draw.ellipse(screen, (255, 255, 255), (cloud["x"] + 40, cloud["y"] - 20, 100, 60))
        pygame.draw.ellipse(screen, (255, 255, 255), (cloud["x"] + 80, cloud["y"], 120, 60))

    # Countdown 
    elapsed = (pygame.time.get_ticks() - start_time) / 1000
    if elapsed < 3:
        # lock movement
        velocity_x = 0
        velocity_y = 0

        # compute ground and snap car
        x1 = x + terrain_offset
        x2 = x1 + 20
        y1 = get_ground_y(x1)
        y2 = get_ground_y(x2)
        ground_y = y1
        slope = y2 - y1
        y = ground_y - car_height / 2
        on_ground = True

        # draw terrain
        points = []
        for i in range(0, WIDTH, 5):
            world_x = i + terrain_offset
            terrain_y = get_ground_y(world_x)
            points.append((i, terrain_y))
        points.append((WIDTH, HEIGHT))
        points.append((0, HEIGHT))
        pygame.draw.polygon(screen, (100, 200, 100), points)

        distance = 0

        # finish line
        finish_x_screen = finish_distance - distance + x
        if 0 < finish_x_screen < WIDTH:
            pygame.draw.line(screen, (255, 255, 255), (finish_x_screen, 0), (finish_x_screen, HEIGHT), 5)

        # draw car
        rotated_car = pygame.transform.rotozoom(car, angle, 1)
        rect = rotated_car.get_rect(center=(x + 40, y + 25))
        screen.blit(rotated_car, rect)

        # draw countdown / start text
        countdown = 3 - int(elapsed)
        if countdown > 0:
            text = big_font.render(str(countdown), True, (255, 255, 255))
        else:
            text = big_font.render("START!", True, (255, 255, 255))
        rect = text.get_rect(center=(WIDTH//2, HEIGHT//2))
        screen.blit(text, rect)

        pygame.display.flip()
        clock.tick(60)
        continue

    keys = pygame.key.get_pressed()

    # Restart
    if crashed or finished:
        if keys[pygame.K_r]:
            reset()
        msg = "CRASH!" if crashed else "FINISHED!"
        text = big_font.render(msg + " Press R to restart", True, (255, 255, 255))
        rect = text.get_rect(center=(WIDTH//2, HEIGHT//2))
        screen.blit(text, rect)
        pygame.display.flip()
        clock.tick(60)
        continue
        
    finish_flag = pygame.transform.scale(finish_flag, (80, 120))

    # Movement
    if on_ground:
        if keys[pygame.K_LEFT]:
            velocity_x -= acceleration
        if keys[pygame.K_RIGHT]:
            velocity_x += acceleration

    if on_ground:
        velocity_x *= friction
    else:
        velocity_x *= 0.99

    terrain_offset += velocity_x

    # Distance traveled
    distance = abs(terrain_offset - start_offset)

    # Finish check
    if distance >= finish_distance:
        finished = True
        if finish_time is None:
            finish_time = pygame.time.get_ticks()

    # Air rotation
    if not on_ground:
        if keys[pygame.K_RIGHT]:
            angle += rotation_speed
        if keys[pygame.K_LEFT]:
            angle -= rotation_speed
    # Jump
    if keys[pygame.K_SPACE] and on_ground:
        velocity_y = jump_strength

    # Gravity
    velocity_y += gravity
    y += velocity_y
    
    x1 = x + terrain_offset
    x2 = x1 + 5

    y1 = get_ground_y(x1)
    y2 = get_ground_y(x2)

    ground_y = y1
    slope = y2 - y1

    # Hill physics
    if on_ground:
        if slope > 0:
            velocity_x += 0.2
        elif slope < 0:
            velocity_x -= 0.2

    # Launch
    if on_ground and slope > 5 and velocity_x > 5:
        on_ground = False
        velocity_y = -abs(velocity_x) * 0.3


        # Collision
    if y >= ground_y - car_height / 2 - 8:
        y = ground_y - car_height / 2
        velocity_y = 0

        if angle > 180:
            angle -= 360

        # crash detection
        if abs(angle) > 90:
            crashed = True
            on_ground = False
        else:
            on_ground = True
            
    else:
        on_ground = False



    # Align to terrain
    if on_ground:
        target_angle = -math.degrees(math.atan2(slope, 5))
        angle += (target_angle - angle) * 0.30

    # Draw terrain
    points = []
    for i in range(0, WIDTH, 5):
        world_x = i + terrain_offset
        terrain_y = get_ground_y(world_x)
        points.append((i, terrain_y))

    points.append((WIDTH, HEIGHT))
    points.append((0, HEIGHT))

    pygame.draw.polygon(screen, (100, 200, 100), points)

    # Draw finish line
    finish_x_screen = finish_distance - distance + x
    if 0 < finish_x_screen < WIDTH:
         flag_rect = finish_flag.get_rect(midbottom=(finish_x_screen, ground_y))
         screen.blit(finish_flag, flag_rect)

    # Draw player
    rotated_car = pygame.transform.rotozoom(car, angle, 1)
    rect = rotated_car.get_rect(center=(x + 40, y + 25))
    screen.blit(rotated_car, rect)

    pygame.display.flip()
    clock.tick(60)
    
pygame.quit()
sys.exit()
