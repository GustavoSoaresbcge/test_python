import pgzrun
import random
from platformer import *

TILE_SIZE = 18
ROWS = 30
COLS = 20

WIDTH = TILE_SIZE * ROWS
HEIGHT = TILE_SIZE * COLS
TITLE = "Platformer Game"

game_state = 'menu'
muted = False
sounds_to_control = ['hurt', 'diamond', 'evileye_hurt', 'goblin_hurt', 'jump', 'punch', 'slime_hurt',
                     'trampoline', 'unlock', 'confirm_menu']

sound_button = Actor("sound_button", topleft=(10, 10))
start_button = Actor("start_button", center=(WIDTH / 2, HEIGHT / 2 - 30))
exit_button = Actor("exit_button", center=(WIDTH / 2, HEIGHT / 2 + 40))
back_menu_title = Actor('back_menu_title', center=(WIDTH / 2, 80))

music.play('menu_theme')

platforms = build("platformer_platforms.csv", TILE_SIZE)
background_deep = build("platformer_background_deep.csv", TILE_SIZE)
trampolines = build("platformer_trampoline.csv", TILE_SIZE)
initial_diamonds_on_map = build("platformer_diamonds.csv", TILE_SIZE)
diamonds = initial_diamonds_on_map.copy() # Lista de diamantes ativos no jogo
obstacles = build("platformer_obstacles.csv", TILE_SIZE)
decorations = build("platformer_decorations.csv", TILE_SIZE)
doors = build("platformer_door.csv", TILE_SIZE)
levers = build("platformer_lever.csv", TILE_SIZE)

raw_enemies_data = build("platformer_enemies.csv", TILE_SIZE)
enemies = []

lifes = []
initial_life_x = 50
life_y = 15
life_spacing = 20
for i in range(3):
    life_actor = Actor("life_full")
    life_actor.topleft = (initial_life_x + i * life_spacing, life_y)
    lifes.append(life_actor)

diamonds_hud_actors = []
initial_diamond_x = 50
diamond_hud_y = 30
diamond_spacing = 20
player_max_diamonds = len(initial_diamonds_on_map)
for i in range(player_max_diamonds):
    diamond_actor_hud = Actor("diamond_empty")
    diamond_actor_hud.topleft = (initial_diamond_x + i * diamond_spacing, diamond_hud_y)
    diamonds_hud_actors.append(diamond_actor_hud)

color_key = (0, 0, 0)
player_stand = Sprite("stand.png", (0, 0, 18, 18), 5, color_key, 30)
player_hurt = Sprite("stand_hurt.png", (0, 0, 18, 18), 5, color_key, 15)
player_attack = Sprite("attack.png", (0, 0, 18, 18), 5, color_key, 15)
player_trampoline_jump = Sprite("jump.png", (0, 0, 18, 18), 6, color_key, 12)
slime_run = Sprite("slime_run.png", (0, 0, 16, 16), 6, color_key, 12)
slime_hurt = Sprite("slime_hurt.png", (0, 0, 16, 16), 6, color_key, 12)
slime_hurt_atk = Sprite("slime_hurt_atk.png", (0, 0, 16, 16), 8, color_key, 12)
evileye_fly = Sprite("evileye_fly.png", (0, 0, 16, 16), 4, color_key, 12)
evileye_hurt = Sprite("evileye_hurt.png", (0, 0, 16, 16), 5, color_key, 12)
goblin_run = Sprite("goblin_run.png", (0, 0, 16, 16), 6, color_key, 12)
goblin_hurt = Sprite("goblin_hurt.png", (0, 0, 16, 16), 6, color_key, 12)

player = SpriteActor(player_stand)
player.bottomleft = (0, TILE_SIZE * 10)
player.velocity_x = 3
player.velocity_y = 0
player.jumping = False
player.alive = True
player.scale = 1
player.attack_hitbox = Rect(0, 0, TILE_SIZE + 4, TILE_SIZE)
player.is_attacking = False
player.attack_timer = 0.0
player.attack_cooldown = 0.5
player.is_on_trampoline_jump = False
player.is_hurt = False
player.hurt_timer = 0.0
player.max_lives = 3
player.lives = float(player.max_lives)
player.invulnerable = False
player.invulnerable_timer = 0
INVULNERABILITY_DURATION = 1.5
DAMAGE_EFFECT_DURATION = 0.2
PLAYER_KNOCKBACK_X = -3
PLAYER_KNOCKBACK_Y = -5

player.diamonds_collected = 0
player.max_diamonds = player_max_diamonds

gravity = 1
jump_velocity = -10
over = False
win = False
is_door_open = False

for lever in levers:
    lever.state = 'off'
    lever.animation_timer = 0
    lever.animation_frame = 0

for raw_enemy_actor in raw_enemies_data:
    enemy_type = raw_enemy_actor.image

    enemy_sprite_actor = None
    if enemy_type == "tiles/tile_0145":
        enemy_sprite_actor = SpriteActor(slime_run)
        enemy_sprite_actor.type = 'slime'
        enemy_sprite_actor.hurt_sprite = slime_hurt
        enemy_sprite_actor.hurt_sound = 'slime_hurt'
    elif enemy_type == "tiles/tile_0147":
        enemy_sprite_actor = SpriteActor(evileye_fly)
        enemy_sprite_actor.type = 'evil_eye'
        enemy_sprite_actor.patrol_range = TILE_SIZE * 1
        enemy_sprite_actor.hurt_sprite = evileye_hurt
        enemy_sprite_actor.hurt_sound = 'evileye_hurt'
    elif enemy_type == "tiles/tile_0146":
        enemy_sprite_actor = SpriteActor(goblin_run)
        enemy_sprite_actor.type = 'goblin'
        enemy_sprite_actor.patrol_range = TILE_SIZE * 2
        enemy_sprite_actor.hurt_sprite = goblin_hurt
        enemy_sprite_actor.hurt_sound = 'goblin_hurt'
    else:
        continue

    if enemy_sprite_actor:
        enemy_sprite_actor.pos = raw_enemy_actor.pos
        enemy_sprite_actor.health = 2
        enemy_sprite_actor.is_hurt = False
        enemy_sprite_actor.hurt_timer = 0.0
        enemy_sprite_actor.run_sprite = enemy_sprite_actor.sprite
        enemy_sprite_actor.bottom = raw_enemy_actor.bottom
        enemy_sprite_actor.initial_x = enemy_sprite_actor.x
        enemy_sprite_actor.direction = 1
        enemy_sprite_actor.speed = 1
        enemy_sprite_actor.original_speed = enemy_sprite_actor.speed
        enemy_sprite_actor.is_paused = False
        enemy_sprite_actor.patrol_range = TILE_SIZE * 1
        enemies.append(enemy_sprite_actor)

screen_shake_duration = 0.0
screen_shake_intensity = 0


def draw():
    screen.clear()

    if game_state == 'menu':
        screen.blit("background_menu", (0, 0))
        back_menu_title.draw()
        screen.draw.text("Menu Principal", center=(WIDTH / 2, 80), fontsize=34, color="white")
        start_button.draw()
        exit_button.draw()

    elif game_state == 'playing':
        draw_game()

    sound_button.draw()


def draw_game():
    global screen_shake_duration, screen_shake_intensity, life_actor
    screen.clear()

    offset_x, offset_y = 0, 0
    if screen_shake_duration > 0:
        offset_x = random.randint(-screen_shake_intensity, screen_shake_intensity)
        offset_y = random.randint(-screen_shake_intensity, screen_shake_intensity)

    screen.blit("background", (offset_x, offset_y))
    for element_list in [platforms, background_deep, trampolines, diamonds, obstacles, decorations, doors,
                         levers, enemies]:
        for item in element_list:
            item.draw()

    for i in range(player.max_lives):
        life_actor = lifes[i]
        if player.lives >= i + 1:
            life_actor.image = 'life_full'
        elif player.lives >= i + 0.5:
            life_actor.image = 'life_half'
        else:
            life_actor.image = 'life_empty'
        life_actor.draw()

    for i in range(player.max_diamonds):
        diamond_hud_actor = diamonds_hud_actors[i]
        if player.diamonds_collected > i:
            diamond_hud_actor.image = 'diamond_hud'
        else:
            diamond_hud_actor.image = 'diamond_empty'
        diamond_hud_actor.draw()

    if player.alive:
        player.draw()

    if over:
        screen.clear()
        screen.blit("background_badend", (0, 0))
        back_menu_title.draw()
        screen.draw.text("Game Over!", center=(WIDTH / 2, 80), fontsize=34, color="red")
    if win:
        screen.clear()
        screen.blit("background_goodend", (0, 0))
        back_menu_title.draw()
        screen.draw.text("You Win!", center=(WIDTH / 2, 80), fontsize=34, color="green")


def update(dt):
    if game_state == 'playing':
        update_game(dt)


def update_game(dt):
    global over, win, is_door_open, screen_shake_duration, screen_shake_intensity
    if not player.alive:
        return

    if screen_shake_duration > 0:
        screen_shake_duration -= dt
        if screen_shake_duration <= 0:
            screen_shake_duration = 0
            screen_shake_intensity = 0

    if player.invulnerable:
        player.invulnerable_timer -= dt
        if player.invulnerable_timer <= 0:
            player.invulnerable = False

    update_player_state(dt)
    handle_movement_and_collisions(dt)
    update_trampolines(dt)
    update_levers(dt)
    update_enemies(dt)
    check_hazards_and_collectibles()


def on_mouse_down(pos):
    if start_button.collidepoint(pos):
        sounds.confirm_menu.play()
        start_button.image = 'press_start_button'
    elif exit_button.collidepoint(pos):
        sounds.confirm_menu.play()
        exit_button.image = 'press_exit_button'


def on_mouse_up(pos):
    global muted, game_state
    start_button.image = 'start_button'
    exit_button.image = 'exit_button'

    if sound_button.collidepoint(pos):
        muted = not muted
        sound_button.image = 'press_sound_button' if muted else 'sound_button'
        music.set_volume(0 if muted else 1)
        for s in sounds_to_control:
            if hasattr(sounds, s):
                getattr(sounds, s).set_volume(0 if muted else 1)

    if game_state == 'menu':
        if start_button.collidepoint(pos):
            game_state = 'playing'
            music.stop()
            music.play('biomesland_theme')
        elif exit_button.collidepoint(pos):
            exit()


def update_player_state(dt):
    if player.is_attacking:
        player.attack_timer -= dt
        if player.attack_timer <= 0:
            player.is_attacking = False
    else:
        if player.attack_cooldown > 0:
            player.attack_cooldown -= dt

    if player.is_hurt:
        player.hurt_timer -= dt
        if player.hurt_timer <= 0:
            player.is_hurt = False

    if player.flip_x:
        player.attack_hitbox.center = (player.centerx - TILE_SIZE, player.centery)
    else:
        player.attack_hitbox.center = (player.centerx + TILE_SIZE, player.centery)

    update_player_sprite()


def update_player_sprite():
    if player.is_hurt:
        player.sprite = player_hurt
    elif player.is_attacking:
        player.sprite = player_attack
    elif player.is_on_trampoline_jump:
        player.sprite = player_trampoline_jump
    else:
        player.sprite = player_stand


def handle_movement_and_collisions(dt):
    dx = 0
    if not player.is_attacking:
        if keyboard.LEFT or keyboard.a:
            dx = -player.velocity_x
            player.flip_x = True
        elif keyboard.RIGHT or keyboard.d:
            dx = player.velocity_x
            player.flip_x = False
    player.x += dx

    for obj in platforms:
        if player.colliderect(obj):
            if dx > 0:
                player.right = obj.left
            elif dx < 0:
                player.left = obj.right

    player.velocity_y += gravity
    player.y += player.velocity_y

    for obj in platforms:
        if player.colliderect(obj):
            if player.velocity_y > 0:
                player.bottom = obj.top
                player.jumping = False
                player.velocity_y = 0
                player.is_on_trampoline_jump = False
            elif player.velocity_y < 0:
                player.top = obj.bottom
                player.velocity_y = 0

    if player.left < 0:
        player.left = 0
    if player.right > WIDTH:
        player.right = WIDTH
    if player.top > HEIGHT and not player.invulnerable:
        trigger_player_damage(1)
        player.bottomleft = (0, TILE_SIZE * 10)
        player.velocity_y = 0


def update_trampolines(dt):
    if player.collidelist(trampolines) != -1:
        if player.velocity_y > 0:
            trampoline_object = trampolines[player.collidelist(trampolines)]
            player.bottom = trampoline_object.top
            player.velocity_y = jump_velocity * 2
            player.jumping = True
            player.is_on_trampoline_jump = True
            sounds.trampoline.play()
            trampoline_object.image = 'trampoline_on'
            trampoline_object.timer = 0.3

    for trampoline in trampolines:
        if hasattr(trampoline, 'timer'):
            trampoline.timer -= dt
            if trampoline.timer <= 0:
                trampoline.image = 'trampoline_off'
                del trampoline.timer


def update_levers(dt):
    global is_door_open
    for lever in levers:
        if lever.state == 'turning_on' or lever.state == 'turning_off':
            lever.animation_timer -= dt
            if lever.animation_timer <= 0:
                lever.animation_frame += 1
                lever.animation_timer = 0.15

                if lever.state == 'turning_on':
                    if lever.animation_frame == 1:
                        lever.image = 'lever_1'
                    elif lever.animation_frame == 2:
                        lever.image = 'lever_2'
                        lever.state = 'on'
                        is_door_open = True
                        toggle_door_sprites()

                elif lever.state == 'turning_off':
                    if lever.animation_frame == 1:
                        lever.image = 'lever_1'
                    elif lever.animation_frame == 2:
                        lever.image = 'lever_0'
                        lever.state = 'off'
                        is_door_open = False
                        toggle_door_sprites()


def toggle_door_sprites():
    image_name = 'door_open' if is_door_open else 'door_closed'
    for d in doors:
        d.image = image_name
    try:
        sounds.unlock.play()
    except:
        pass


def start_screen_shake(duration, intensity):
    global screen_shake_duration, screen_shake_intensity
    screen_shake_duration = duration
    screen_shake_intensity = intensity


def update_enemies(dt):
    enemies_to_remove = []
    for enemy in enemies:
        if enemy.is_hurt:
            enemy.hurt_timer -= dt
            if enemy.hurt_timer <= 0:
                enemy.is_hurt = False
                enemy.sprite = enemy.run_sprite

        else:
            if enemy.is_paused:
                enemy.pause_timer -= dt
                if enemy.pause_timer <= 0:
                    enemy.is_paused = False
                    enemy.speed = enemy.original_speed
            else:
                if random.random() < 0.010:
                    enemy.is_paused = True
                    enemy.original_speed = enemy.speed
                    enemy.speed = 0
                    enemy.pause_timer = 2
            if not enemy.is_paused:
                enemy.x += enemy.speed * enemy.direction
                if abs(enemy.x - enemy.initial_x) > enemy.patrol_range:
                    enemy.direction *= -1
                    enemy.flip_x = not enemy.flip_x

        if player.is_attacking:
            enemy_rect = Rect(enemy.left, enemy.top, enemy.width, enemy.height)
            if player.attack_hitbox.colliderect(enemy_rect) and not enemy.is_hurt:
                enemy.health -= 1
                enemy.is_hurt = True
                enemy.hurt_timer = 0.3
                enemy.sprite = enemy.hurt_sprite

                try:
                    getattr(sounds, enemy.hurt_sound).play()
                except Exception as e:
                    print(f"Não foi possível tocar o som '{enemy.hurt_sound}': {e}")

                if enemy.health <= 0:
                    enemies_to_remove.append(enemy)

    for enemy in enemies_to_remove:
        enemies.remove(enemy)


def check_hazards_and_collectibles():
    global over
    if player.collidelist(obstacles) != -1 and not player.invulnerable:
        trigger_player_damage(1, knockback=True)

    if not player.invulnerable:
        collided_enemy_index = player.collidelist(enemies)
        if collided_enemy_index != -1:
            enemy = enemies[collided_enemy_index]
            if player.bottom <= enemy.centery and player.velocity_y > 0:
                player.velocity_y = jump_velocity * 0.75
                player.jumping = True
                try:
                    sounds.bounce.play()
                except:
                    pass
            else:
                trigger_player_damage(0.5)

    if player.lives <= 0:
        player.alive = False
        over = True
        music.stop()
        music.play('badend')

    for diamond in diamonds:
        if player.colliderect(diamond):
            try:
                sounds.diamond.play()
            except:
                pass
            diamonds.remove(diamond)
            player.diamonds_collected += 1


def trigger_player_damage(amount, knockback=False):
    if not player.invulnerable:
        player.lives -= amount
        player.is_hurt = True
        player.hurt_timer = 0.4
        player.invulnerable = True
        player.invulnerable_timer = INVULNERABILITY_DURATION
        start_screen_shake(0.3, 3)
        try:
            sounds.hurt.play()
        except:
            pass

        if knockback:
            player.velocity_y = PLAYER_KNOCKBACK_Y
            player.x += PLAYER_KNOCKBACK_X * 5 if not player.flip_x else abs(PLAYER_KNOCKBACK_X) * 5
            player.jumping = True


def on_key_down(key):
    global win
    if key == keys.UP and not player.jumping and not player.is_attacking:
        player.velocity_y = jump_velocity
        sounds.jump.play()
        player.jumping = True

    if key == keys.SPACE and not player.is_attacking and player.attack_cooldown <= 0:
        player.is_attacking = True
        sounds.punch.play()
        player.attack_timer = 0.2
        player.attack_cooldown = 0.5

    if key == keys.F and player.alive:
        lever_collided_index = player.collidelist(levers)
        if lever_collided_index != -1:
            lever = levers[lever_collided_index]
            if lever.state == 'off':
                lever.state = 'turning_on'
                lever.animation_frame = 0
                lever.animation_timer = 0.15
            elif lever.state == 'on':
                lever.state = 'turning_off'
                lever.animation_frame = 0
                lever.animation_timer = 0.15

    if key == keys.F and is_door_open and player.collidelist(doors) != -1:
        win = True
        player.alive = False
        music.stop()
        music.play('godend')


pgzrun.go()