import sys

import pygame as py
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[2]))

from Aircraft.module.file_manager.config import resolve_asset
from Aircraft.module.file_manager.logger import log
from Aircraft.module.file_manager.loader import ImageLoaderConverter
from Aircraft.module.surface import ScrollingBG

from random import randint
from os import listdir
from Aircraft.menu.settings_menu import SettingsMenu
from Aircraft.core.bootstrap import create_context
from Aircraft.core import standard_curs, click_cursor, invisible_cursor, visible_cursor
from Aircraft.core.app_state import GameState
from Aircraft.core.constants import Color, PathAsset


class Game:
    def __init__(self, boot):
        self.boot = boot
        self.speed_w1 = 0
        self.speed_w2 = 0
        self.max_score = 1
        self.level = {"level": 0}
        self.enemy_timer_spawn = 3500
        self.boot.global_event.scene.add_scene("Settings", SettingsMenu)

        self._bg_speed_ = 0.0015 * boot.width

        self.general_speed = (self.boot.fps.fps / 100)

        self.IMGS_PATH = resolve_asset("assets/player")

        log.info("Start load player images...")
        self._player_img = [
            py.image.load(self.IMGS_PATH + "/" + file).convert_alpha()
            for file in sorted(listdir(self.IMGS_PATH))
        ]
        self._player_imgs = [
            py.transform.scale(
                player_img,
                ((0.12 * boot.width), (0.06 * boot.height)),
            )
            for player_img in self._player_img
        ]
        self.change_img = boot.global_event.custom_type()
        log.info("Player images successfully load.")
        self._player = self._player_imgs[0]
        self._player_rect = self._player.get_rect()
        self._player_speed = (0.0018 * boot.width) / self.general_speed

        self._enemy = ImageLoaderConverter("assets/pictures/enemy.png", ((0.0677 * boot.width), (0.0329 * boot.height)))

        def _create_enemy(speed_w1, speed_w2):
            enemy_rect = py.Rect(
                boot.width, randint(
                    0, int(boot.height - self._enemy.image.height)
                ), *self._enemy.get_size()
            )
            enemy_speed = randint(speed_w1, speed_w2) / self.general_speed
            return [self._enemy.show(), enemy_rect, enemy_speed]

        self.enemy_spawn = boot.global_event.custom_type()

        self._bonus = ImageLoaderConverter(
            "assets/pictures/bonus.png",
            (0.031 * boot.width, 0.0565 * boot.height)
        )

        def _create_bonus():
            bonus_rect = py.Rect(
                randint(0, int(boot.width)), -1000, *self._bonus.get_size()
            )
            bonus_speed = 0
            return [self._bonus.show(), bonus_rect, bonus_speed]

        self._create_bonus = _create_bonus
        self._create_enemy = _create_enemy

        self.create_bonus = boot.global_event.custom_type()

    def get(self):
        return self.boot

    def source(
            self, speed_w1, speed_w2, max_score, level: dict,
            enemy_timer_spawn
    ):
        self.speed_w1 = speed_w1
        self.speed_w2 = speed_w2
        self.max_score = max_score
        self.level = level
        self.enemy_timer_spawn = enemy_timer_spawn

    def run(self):
        fon_background = ScrollingBG(self.boot.bg, self._bg_speed_)

        self.boot.global_event.mouse.event_button_check(
            standard_curs, click_cursor, self.boot.audio.sfx.hover
        )

        def background():
            fon_background.update()
            fon_background.draw(self.boot.main_surface)

        self.boot.fps.set_fps(90)

        img_index = 0
        scores = 0
        bonuses = []
        enemies = []

        last_score_render = -1
        score_text_cache = self.boot.font_lib.base_font.render_font().render(
            "0", True, Color.BLACK
        )

        py.time.set_timer(self.enemy_spawn, self.enemy_timer_spawn)
        py.time.set_timer(self.change_img, 125)
        py.time.set_timer(self.create_bonus, 2500)

        def clean_bon_and_en():
            """Delete all bonuses and enemies"""
            bonuses.clear()
            enemies.clear()

        def start():
            invisible_cursor()
            self.boot.audio.music.music_load(PathAsset.sound.sound_game)
            self.boot.audio.music.music_unpause()

        start()

        while GameState.work:
            for event_ in self.boot.global_event.event_pool():
                if event_.type == py.QUIT:
                    py.quit()
                    sys.exit()
                if event_.type == py.KEYDOWN:
                    if event_.key == py.K_ESCAPE:
                        self.boot.audio.music.music_pause()
                        self.boot.audio.music.music_load(PathAsset.sound.sound_menu)
                        # boot.global_event.scene.set_current_scene(settings.run)
                        GameState.work = self.boot.global_event.scene.get("Settings").run()
                        # boot.global_event.scene.close_scene()
                        if GameState.work:
                            start()

                if event_.type == self.create_bonus:
                    bonuses.append(self._create_bonus())

                if event_.type == self.enemy_spawn:
                    enemies.append(self._create_enemy(self.speed_w1, self.speed_w2))

                if event_.type == self.change_img:
                    img_index += 1
                    if img_index == len(self._player_imgs):
                        img_index = 0
                    _player = self._player_imgs[img_index]

            pressed_keys = py.key.get_pressed()

            background()

            self.boot.main_surface.blit(self._player, self._player_rect)

            enemies_to_keep = []
            for enemy in enemies:
                enemy[1].x -= enemy[2]
                self.boot.main_surface.blit(enemy[0], enemy[1])

                if enemy[1].left >= -200:
                    if self._player_rect.colliderect(enemy[1]):
                        GameState.work = False
                        self.boot.audio.music.music_all(PathAsset.sound.sound_menu)
                    else:
                        enemies_to_keep.append(enemy)
            enemies.clear()
            enemies.extend(enemies_to_keep)

            bonuses_to_keep = []
            for bonus in bonuses:
                bonus[1].x -= bonus[2]
                bonus[1].y += (2 / self.general_speed)
                self.boot.main_surface.blit(bonus[0], bonus[1])

                if bonus[1].bottom <= (self.boot.height + 300):
                    if self._player_rect.colliderect(bonus[1]):
                        scores += 1
                    else:
                        bonuses_to_keep.append(bonus)
            bonuses.clear()
            bonuses.extend(bonuses_to_keep)

            if pressed_keys[py.K_DOWN] and not self._player_rect.bottom >= self.boot.height:
                self._player_rect = self._player_rect.move(0, self._player_speed)

            if pressed_keys[py.K_UP] and not self._player_rect.top <= 0:
                self._player_rect = self._player_rect.move(0, -self._player_speed)

            if pressed_keys[py.K_RIGHT] and not self._player_rect.right >= self.boot.width:
                self._player_rect = self._player_rect.move(self._player_speed, 0)

            if pressed_keys[py.K_LEFT] and not self._player_rect.left <= 0:
                self._player_rect = self._player_rect.move(-self._player_speed, 0)

            if scores >= self.max_score:
                if self.boot.config.get_value("level", 0) < self.level.get("level"):
                    self.boot.config.writer(self.level)
                GameState.work = False

            if scores != last_score_render:
                score_text_cache = self.boot.font_lib.base_font.render_font().render(str(scores), True, Color.BLACK)
                last_score_render = scores

            self.boot.main_surface.blit(
                score_text_cache,
                (self.boot.main_surface.get_width() - 0.029 * self.boot.width, 0)
            )
            self.boot.get_fps(
                self.boot.font_lib.game_font, Color.RED,
                (0.0036 * self.boot.width, 0.0065 * self.boot.height), "topleft"
            )
            self.boot.fps.tick()
            self.boot.display.update_display()

        GameState.work = True
        clean_bon_and_en()
        self.boot.fps.set_fps(60)
        self._player_rect.x, self._player_rect.y = 0, 0
        self.boot.audio.music.set_position()
        self.boot.audio.music.music_all(PathAsset.sound.sound_menu)
        standard_curs()
        visible_cursor()


if __name__ == "__main__":
    boot = create_context()
    boot.fps.set_fps(60)
    boot.global_event.scene.add_boot(boot)
    boot.global_event.scene.add_scene("Game", Game)
    boot.global_event.scene.push("Game")
    boot.global_event.scene.get("Game").source(1, 3, 30, {"level": 1}, 3500)
    boot.global_event.scene.get_current_scene()
