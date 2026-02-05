import pygame, random, os, sys

#baseconfig
BASE_W, BASE_H = 160, 192
SCALE = 4
FPS = 30
RESPAWN_TIME = FPS * 10
EEPROM = "data/highscore.dat"

STEP = 8
REPEAT_DELAY = 6
REPEAT_RATE = 2

MAX_AMMO = 14
RELOAD_AMOUNT = 7

#init
pygame.init()
pygame.mixer.init()
window = pygame.display.set_mode((BASE_W*SCALE, BASE_H*SCALE))
screen = pygame.Surface((BASE_W, BASE_H))
pygame.display.set_caption("PIXEL RUNNER – ATARI ARCADE")
clock = pygame.time.Clock()

#colours
BLACK=(0,0,0)
WHITE=(240,240,240)
GREY=(120,120,120)
RED=(220,60,60)
YELLOW=(240,200,0)
BLUE=(80,160,255)
GREEN=(80,220,120)
PURPLE=(180,80,200)
CYAN=(80,200,200)

hud_font = pygame.font.SysFont("courier", 12, bold=True)

#sound
coin_snd  = pygame.mixer.Sound("sounds/coin.wav")
bomb_snd  = pygame.mixer.Sound("sounds/bomb.wav")
power_snd = pygame.mixer.Sound("sounds/power.wav")
shoot_snd = pygame.mixer.Sound("sounds/shoot.wav")
over_snd  = pygame.mixer.Sound("sounds/gameover.wav")

#eeprom
os.makedirs("data", exist_ok=True)
if not os.path.exists(EEPROM):
    open(EEPROM, "w").write("0")

high_score = int(open(EEPROM).read() or 0)

def save_highscore(s):
    open(EEPROM, "w").write(str(s))

player = pygame.Rect(76,160,8,8)
vel_y = 0
left_hold = right_hold = 0

#gamelocig
score = 0
lives = 3.0
ammo = MAX_AMMO

shake = 0
crt_wobble = 0

objects = []
enemy = None
enemy_respawn = 0

enemy_bullets = []
player_bullets = []
shoot_cool = 0

#logic_spawn
def spawn_object():
    r = random.random()
    if r < 0.30: t = "coin"
    elif r < 0.75: t = "bomb"
    elif r < 0.88: t = "ammo"
    else: t = "life"
    objects.append([random.randint(0,BASE_W-6), -6, t])

def spawn_enemy():
    return {
        "x": random.randint(0, BASE_W-12),
        "y": 30,
        "hp": 2,
        "dir": random.choice([-1,1]),
        "cool": 0
    }

#entities
def draw_player(p):
    pygame.draw.rect(screen, CYAN, p, 1)
    pygame.draw.rect(screen, CYAN, (p.x+3,p.y+3,2,2))

def draw_enemy(e):
    x,y = e["x"],e["y"]
    pygame.draw.rect(screen, PURPLE, (x,y,12,8), 1)
    pygame.draw.rect(screen, PURPLE, (x+2,y+2,2,2))
    pygame.draw.rect(screen, PURPLE, (x+8,y+2,2,2))

def draw_coin(x,y,f):
    r = 2 if f%2 else 3
    pygame.draw.circle(screen, YELLOW, (x+3,y+3), r, 1)

def draw_bomb(x,y,f):
    pygame.draw.circle(screen, RED, (x+3,y+3), 3)
    if f%10 < 5:
        pygame.draw.line(screen, YELLOW, (x+3,y), (x+3,y-2))

def draw_ammo(x,y):
    pygame.draw.rect(screen, WHITE, (x,y+1,2,4))
    pygame.draw.rect(screen, WHITE, (x+3,y+1,2,4))

def draw_life(x,y):
    pygame.draw.rect(screen, RED, (x,y,2,2))
    pygame.draw.rect(screen, RED, (x+3,y,2,2))
    pygame.draw.rect(screen, RED, (x+1,y+2,3,3))

def draw_heart(x,y,half=False):
    draw_life(x,y)
    if half:
        pygame.draw.rect(screen, BLACK, (x+3,y,3,5))

def draw_ammo_bar():
    x = 2
    for i in range(MAX_AMMO):
        pygame.draw.rect(screen, WHITE if i<ammo else GREY, (x,2,6,4))
        x+=7

def crt_scanlines():
    for y in range(0,BASE_H,2):
        pygame.draw.line(screen,(0,0,0),(0,y),(BASE_W,y))

spawn_timer = 0
frame = 0
running = True

while running:
    clock.tick(FPS)
    frame+=1
    screen.fill(BLACK)

    for e in pygame.event.get():
        if e.type==pygame.QUIT:
            pygame.quit(); sys.exit()

        if e.type==pygame.KEYDOWN:
            if e.key==pygame.K_LEFT:
                player.x-=STEP; left_hold=1
            if e.key==pygame.K_RIGHT:
                player.x+=STEP; right_hold=1
            if e.key==pygame.K_UP and shoot_cool==0 and ammo>0:
                player_bullets.append([player.x+3,player.y])
                ammo-=1
                shoot_snd.play()
                shoot_cool=8

        if e.type==pygame.KEYUP:
            if e.key==pygame.K_LEFT: left_hold=0
            if e.key==pygame.K_RIGHT: right_hold=0

    if left_hold:
        left_hold+=1
        if left_hold>REPEAT_DELAY and left_hold%REPEAT_RATE==0:
            player.x-=STEP
    if right_hold:
        right_hold+=1
        if right_hold>REPEAT_DELAY and right_hold%REPEAT_RATE==0:
            player.x+=STEP

    shoot_cool=max(0,shoot_cool-1)

    vel_y+=1
    player.y+=vel_y
    if player.y>=160:
        player.y=160; vel_y=0

    player.x=max(0,min(BASE_W-8,player.x))

    spawn_timer+=1
    if spawn_timer>22:
        spawn_timer=0
        spawn_object()

    if enemy is None:
        enemy_respawn+=1
        if enemy_respawn>=RESPAWN_TIME:
            enemy=spawn_enemy()
            enemy_respawn=0

    for o in objects:
        o[1]+=2

    if enemy:
        enemy["x"]+=enemy["dir"]
        if enemy["x"]<=0 or enemy["x"]>=BASE_W-12:
            enemy["dir"]*=-1
        enemy["cool"]+=1
        if enemy["cool"]>18:
            enemy["cool"]=0
            enemy_bullets.append([enemy["x"]+6,enemy["y"]+8])

    for b in enemy_bullets: b[1]+=4
    for b in player_bullets: b[1]-=4
    for o in objects[:]:
        if player.colliderect(pygame.Rect(o[0],o[1],6,6)):
            if o[2]=="coin": score+=10; coin_snd.play()
            elif o[2]=="bomb": lives-=1; bomb_snd.play(); shake=10
            elif o[2]=="ammo": ammo=min(MAX_AMMO,ammo+RELOAD_AMOUNT); power_snd.play()
            elif o[2]=="life": lives=min(3.0,lives+0.5); power_snd.play()
            objects.remove(o)

    if enemy:
        er=pygame.Rect(enemy["x"],enemy["y"],12,8)
        for b in player_bullets[:]:
            if er.colliderect(pygame.Rect(b[0],b[1],2,4)):
                enemy["hp"]-=1
                player_bullets.remove(b)
                if enemy["hp"]<=0:
                    score+=20; enemy=None; enemy_respawn=0
                break

    for b in enemy_bullets[:]:
        if player.colliderect(pygame.Rect(b[0],b[1],2,4)):
            lives-=0.5; bomb_snd.play(); crt_wobble=12
            enemy_bullets.remove(b)

    if shake>0: shake-=1
    if crt_wobble>0: crt_wobble-=1
    if score>high_score: 
        high_score=score
    if lives <= 0:
      over_snd.play()
      running = False

    draw_player(player)

    for o in objects:
        if o[2]=="coin": draw_coin(o[0],o[1],frame)
        elif o[2]=="bomb": draw_bomb(o[0],o[1],frame)
        elif o[2]=="ammo": draw_ammo(o[0],o[1])
        elif o[2]=="life": draw_life(o[0],o[1])

    if enemy: draw_enemy(enemy)

    for b in enemy_bullets:
        pygame.draw.rect(screen,WHITE,(b[0],b[1],2,4))
    for b in player_bullets:
        pygame.draw.rect(screen,WHITE,(b[0],b[1],2,4))

    lx=2
    full=int(lives)
    half=lives-full>=0.5
    for _ in range(full):
        draw_heart(lx,8); lx+=7
    if half: draw_heart(lx,8,True)

    draw_ammo_bar()

    screen.blit(hud_font.render(f"SC {score:06d}",1,WHITE),(2,20))
    screen.blit(hud_font.render(f"HI {high_score:06d}",1,WHITE),(BASE_W-80,20))

    crt_scanlines()

    wobble_x = random.randint(-2,2) if crt_wobble>0 else 0
    offset_x = random.randint(-shake,shake) if shake>0 else 0

    window.blit(
        pygame.transform.scale(screen,(BASE_W*SCALE,BASE_H*SCALE)),
        (offset_x+wobble_x, random.randint(-shake,shake) if shake>0 else 0)
    )
    pygame.display.flip()

save_highscore(high_score)
pygame.quit()
