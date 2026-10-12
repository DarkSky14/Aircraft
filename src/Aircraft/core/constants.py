from Aircraft.module.file_manager.config import resolve_asset


class Color:
    BLACK = (0, 0, 0)
    WHITE = (255, 255, 255)
    RED = (255, 0, 0)
    GREEN = (0, 255, 0)
    LIME = (100, 250, 100)


class SoundAsset:
    click_open = resolve_asset("assets/effect/click_open.mp3")
    click_exit = resolve_asset("assets/effect/click_exit.mp3")
    effect_game = resolve_asset("assets/effect/sound3.mp3")
    click_aim = resolve_asset("assets/effect/nice click aim.mp3")
    sound_menu = resolve_asset("assets/music/Menu1 - peace.mp3")
    sound_game = resolve_asset("assets/music/01897.mp3")

class FontAsset:
    roboto = resolve_asset("assets/font/Roboto_Condensed-Regular.ttf")
    noto_sans = resolve_asset("assets/font/NotoSans-Regular.ttf")

class PathAsset:
    sound: SoundAsset = SoundAsset()
    font: FontAsset = FontAsset()