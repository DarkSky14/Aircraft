# IMPROVE.md — ревʼю проєкту Aircraft (pygame)

Ревʼю проведено по всіх 24 `.py`-файлах (≈2400 рядків) та JSON-локалізаціях. Частину тверджень я перевірив невеликими експериментами (pygame-ce 2.5.8, Python 3.13) — такі місця позначено ✔︎ «перевірено». Номери рядків — з вашого архіву.

**Позначки:** 🔴 помилка (код працює не так, як задумано) · 🟠 покращення архітектури / надійності · 🟡 стиль / дрібниці

**Що виправити першим (топ-7):**
1. 🔴 `game.py` — перемога не завершує гру (`_game_work = False` — мертва змінна).
2. 🔴 `game.py` — проходження рівня 1 після рівня 3 *знижує* прогрес у конфігу.
3. 🔴 `config.py` — шляхи працюють тільки на Windows (на Linux/macOS жоден ассет не знаходиться) ✔︎.
4. 🔴 `event.py` — `Task.get_tasks()` пропускає кожну другу задачу ✔︎.
5. 🔴 `render.py` / `button.py` — колір тексту кнопок ігнорується, `print()` у рендері, `border_radius` не діє ✔︎.
6. 🔴 `bootstrap.py` — `set_fps()` без аргументів падає з `NameError` ✔︎.
7. 🟠 `bootstrap.py` — `boot = bootstrap()` виконується при імпорті, god-object на ~60 полів.

## main.py

🟠 **`sys.path.append("..")` — хак навколо структури пакета.**
Він працює лише якщо запускати з теки `Aircraft/`, а імпорти пишуться як `Aircraft.core...` (тобто пакет сам себе «не бачить»). Те саме `sys.path.append("..\\..")` стоїть у 5 файлах `menu/` і `surface.py` — на Linux/macOS це буквально шлях з іменем `..\..` і нічого не робить.
Виправлення: покласти `main.py` на рівень вище (або додати `Aircraft/__main__.py`), додати `__init__.py` в `Aircraft/`, `menu/`, `core/`, запускати `python -m Aircraft`, а всі `sys.path.append` видалити.

---

```python
def main() -> int:
    try:
        scenes.run(main_menu)
    except Exception:
        log.exception("Fatal error")
        return 1
    finally:
        py.quit()
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
```
Це також дозволить прибрати 4 однакові `try/except Exception: log.exception(...); raise` з кожного меню — один обробник на верхньому рівні замість п'яти.

```
project/
├─ pyproject.toml
└─ Aircraft/
   ├─ __init__.py
   ├─ __main__.py      # python -m Aircraft
   └─ ...
```
*Чому:* маніпуляції з `sys.path` ламаються при запуску з іншої теки, з IDE, з PyInstaller, у тестах.

🟠 **Немає коректного завершення.** Після виходу зі сцен не викликаються `py.quit()` і `log.delete_log()` (який взагалі ніхто не викликає, див. `logger.py`). Загорніть запуск у `main()`:

🟠 **Імпорт `Aircraft.core.bootstrap` створює вікно, вантажить звуки та музику.** Див. розділ `core/bootstrap.py` — це головна архітектурна проблема.

---

## core/bootstrap.py

🔴 **`set_fps()` без аргументів падає `NameError`** ✔︎ (рядки 97–108).
`fps = 0` — локальна змінна `bootstrap()`, а всередині `set_fps`/`tick_fps` стоїть `global fps`, тобто шукається *модульна* змінна, якої немає. Працює лише тому, що завжди спочатку викликається `set_fps(60)`.

```python
# було
def set_fps(tick=None):
    global fps
    ...
# стало
def set_fps(tick=None):
    nonlocal fps
    ...
```

Ще краще — маленький клас `FrameClock` з `clock`, `limit`, `tick()` -> `dt` (див. «dt» у розділі `game.py`).

🟡 **Шрифти:** `SysFont("Georgia")`/`"NotoSans"` — на Linux/macOS їх може не бути, і pygame тихо підставить інший. Для української/російської локалізації це ризик «квадратиків» замість кирилиці. Покладіть `.ttf` у `assets/fonts` і вантажте `py.font.Font(path, size)`.

🟠 **`boot = bootstrap()` на рівні модуля (рядок 296).**
Будь-який `import Aircraft.core.bootstrap` — навіть у тесті чи лінтері — відкриває вікно, ініціалізує mixer, вантажить музику й створює лог-файл. Через це кожен модуль у `menu/` мусить мати `if __name__ == "__main__"` лише для налагодження, а юніт-тести неможливі.
Виправлення: залишити функцію `bootstrap()`, а `boot` створювати в `main()` і **передавати** в сцени (через конструктор), а не імпортувати глобально:

```python
class MainMenu(Scene):
    def __init__(self, ctx: AppContext): self.ctx = ctx
```

🟠 **`AppContext` — god-object на ~60 полів, половина з типом `None`.**
`background: None`, `click_cursor: None`, `tick_fps: None` … — це не «значення None», а помилкові анотації (мало бути `Callable[[], None]`). Частина полів ніде не використовується: `bgX`, `bgX2`, `click_open_1`, `effect_game`, `LIME`, `GREEN`, `RUSSIAN` (дублюється через `active_language`). Замкнення (`click_cursor`, `scroll`, `version_game`…) складені в датаклас разом зі станом.
Розбийте на малі сервіси з чіткою відповідальністю:

```python
@dataclass
class Display:  surface: py.Surface; width: int; height: int; ...
class Audio:    music: Music; click: Sound; ...
class Fonts:    big: Font; base: Font; small: Font
class Settings: ...   # обгортка над config з типізованими властивостями
```

🟠 **Звук може зламати запуск.** `Sound(...)` і `Music(...)` піднімають виняток, якщо немає аудіопристрою (ноутбук без звуку, CI, віддалена сесія). Додайте `NullSound`/`NullMusic`, щоб гра працювала без звуку:

```python
try:
    py.mixer.init()
except py.error:
    log.warning("Audio disabled")
    audio = NullAudio()
```

🟠 **Гучності-«магічні числа»:** `0.01` для кліку (`music.py`), `0.05` для наведення, `0.1` для музики. Клік на гучності 1 % майже нечутний. Винесіть у константи/налаштування (слайдер гучності — природний наступний крок).

🟡 **Закоментований код** (рядки 188–191) і коментар `#1373, 761 | 1920, 1080`. Лишайте історію в git, а не в файлі.

🟡 **Магічні коефіцієнти** `0.0473 * height`, `0.0276`, `0.289`, `0.0132`, `0.033`, `0.22`, `0.041`… Складіть їх у один `layout.py` з іменами (`MENU_BUTTON_W = 0.22`, `MENU_BUTTON_GAP = 0.0132`).

🟡 `ImageLoader("assets/Aircraft.ico", ...).show()` може повернути `None` (див. `loader.py`), і `py.display.set_icon(None)` впаде. Перевіряйте результат.

---

## core/contstants.py

🟡 **Опечатка в назві файлу:** `constants.py` → `constants.py`.

🟠 **`PathAsset` / `SoundAsset` — це шляхи до файлів, не URL.** Перейменуйте в `Paths` / `AssetPaths`. Відносні рядки перераховуються через `url_fixer` на імпорті — достатньо `Path`-констант.

🔴 **`click_open_1` вказує на неіснуючий файл** `assets/effect/click_open1.mp3` ✔︎ (у теці лише `click_open.mp3`). Зараз це не падає, бо `Sound` для нього не створюється, але це «міна»: щойно хтось його використає — `FileNotFoundError`. Видаліть або додайте файл. `effect_game` (`sound3.mp3`) теж ніде не використовується.

---

## module/__init__.py

🔴/🟠 **Циркулярні імпорти, що працюють лише завдяки порядку рядків.**
`module/__init__.py` імпортує `UI`, потім `file_manager.json_handler`, а той імпортує `logger`, який робить `from Aircraft.module import url_fixer`. Це працює тільки тому, що `url_fixer` вже встиг імпортуватися на рядку 3. Так само `loader.py: from Aircraft.module import url_fixer, log`. Достатньо, щоб `isort`/`ruff` переставив рядки — і буде `ImportError: cannot import name ... (partially initialized module)`.
Виправлення: імпортувати з конкретних підмодулів (`from Aircraft.module.file_manager.config import url_fixer`), а в `__init__.py` залишити мінімум.

🟠 **Побічний ефект на імпорті:** `log.debug(LIBRARY_ROOT.debug())` (рядок 10) і створення лог-файлу при будь-якому імпорті пакета.

---

## core/app_state.py

🟠 **Глобальні прапорці в класових атрибутах (`MainMenuCache.work = True`).**
Це змінний глобальний стан під виглядом «кешу». Назва вводить в оману (це не кеш, а прапорці виходу з циклів), стан скидається вручну в кінці кожної функції (`LevelCache.work = True`) і **не** скидається, якщо вийшов виняток. Також файл без перенесення рядка в кінці.
Виправлення: цикл сцени повертає результат, прапорець живе локально:

```python
def run(self) -> SceneResult:
    while True:
        for e in events:
            if e.type == py.QUIT: return SceneResult.QUIT
            if esc: return SceneResult.BACK
```

## core/metadata.py

🟡 Версія в коді (`0.3.0`) і в майбутньому `pyproject.toml` розійдуться. Беріть версію з метаданих пакета:

```python
from importlib.metadata import version, PackageNotFoundError
try: __version__ = version("aircraft")
except PackageNotFoundError: __version__ = "0.0.0+dev"
```
Дві функції `get_version/get_author`, що просто повертають константи, — зайва обгортка.

---

## module/event.py

🔴 **`Task.get_tasks()` змінює список під час ітерації — кожна друга задача пропускається** ✔︎.

```python
def get_tasks(self):
    for task in self.tasks:        # ← ітерація по списку, який змінюється
        self.remove_task(task)
        task()
```
Перевірка: для `[A, B, C]` виконуються лише `['A', 'C']`, у списку лишається `B`. У `main_menu.py` кнопка «Settings» ставить `set_func(button_2, options, exit_game)` → у черзі дві задачі, і `exit_game` не виконується. Імовірно, меню саме тому «працює» — помилка маскує нечіткий дизайн сцен (див. нижче). **Після виправлення поведінка зміниться, тому правте разом із SceneManager.**

```python
def get_tasks(self):
    pending, self.tasks = self.tasks, []
    self.status = False
    for task in pending:
        task()
```
(Так задача, що додає нові задачі, теж безпечна.)

🔴 **`mouse_button_down()` реагує на будь-яку кнопку миші.** Права/середня кнопка «натискає» меню. Перевіряйте `event.button == 1` (і краще використовувати `MOUSEBUTTONUP` над тією ж кнопкою, як у нормальних UI).

```python
def left_click(self) -> bool:
    return any(e.type == py.MOUSEBUTTONDOWN and e.button == 1 for e in self.event.events)
```
Окремо: «debounce» 200 мс — милиця; при перевірці лише `button == 1` на `MOUSEBUTTONDOWN` подвійних спрацювань не буде, і дебаунс можна прибрати. Зараз його стан змінюється *всередині запиту* (`mouse_button_down` має побічний ефект), тож повторний виклик у тому ж кадрі повертає інший результат.

🟠 **`SceneManager` заплутаний і містить непрозору логіку.**
`set_current_scene` / `waiting_scene` / `close_scene` з трьома гілками (`scenes[0]`, `scenes[-1]`, «інакше») — майже неможливо передбачити стан; а меню одночасно викликають вкладені цикли напряму (`options()` у `game.py`, `source()` усередині callback кнопки). Є одразу два механізми навігації (стек сцен + прямі виклики) і один зі сторонніх ефектів — `Task`.
Замініть на стек із явними `push/pop`:

```python
class SceneManager:
    def __init__(self): self._stack: list[Scene] = []
    def push(self, scene): self._stack.append(scene)
    def pop(self): self._stack.pop()
    def run(self):
        while self._stack:
            self._stack[-1].run(self)      # сцена сама викликає pop()/push()
```
Тоді `GameState`, `LevelState`, `waiting_scene`, `Task` для навігації стають непотрібні.

🟠 **`Mouse.event_button_check` — машина станів із двох булевих полів** (`mouse_choose`, `wait_button`), які взаємно скидають одне одного. Простіше: щокадру обчислювати «над якою кнопкою курсор» і порівнювати з попереднім кадром — звідси звук наведення і курсор-«рука» виходять без прихованого стану.

🟡 `Mouse.set_config` — не використовується. `comparison_type`/`comparison_key` — назви кращі як `has_event`/`key_pressed`.

---

## module/language.py

🟠 **Дубль `English = {...}` у коді + `english.json`.** Словник у коді старіший (немає ключа `"13"`), і він є запасним значенням `LanguageSetter._basic`. Тримайте одне джерело правди (JSON) і запасний варіант завантажуйте з нього ж.

🟠 **Числові ключі `"0"`, `"12"`, `"6"` — нечитабельно і крихко.** `boot.standard_text.set_base_text("12")` ніхто не розшифрує без відкритого JSON, а «6» використовується і для «Exit», і для «Назад» (у `language_menu`/`level_menu` кнопка «Назад» показує «Exit»). Використовуйте змістовні ключі: `"menu.start"`, `"menu.exit"`, `"settings.effect"`.

🟠 **Мовні назви «English / Українська / Русский» проходять через `set_base_text`** лише тому, що при відсутньому ключі повертається сам ключ. Це «випадкова» поведінка, яка вводить в оману; для назв мов завдайте константи.

🟠 **Тихий fallback на порожній словник:** якщо файлу мови немає, `data = {}`, і UI показує сирі ключі (`"0"`, `"1"`). Краще відкотитися до англійської.

🟡 Рядок `f"%s language | %s file to way %s not found."` — f-префікс не потрібен, у тексті помилка («to way»). `LanguageSetter.checking_typical_language` — незрозуміла назва, і метод одночасно «шукає» й «присвоює».

🟡 Для кількох мов (і множинних форм) подумайте про `gettext`/`babel`, коли рядків побільшає.

---

## module/music.py

🟠 **`_paused` не синхронізований із публічними методами.** `game.py` напряму викликає `music.music_pause()`, який `_paused` не змінює, а `music_all` покладається на цей прапорець.

🟠 **Назва `music_unpause` вводить в оману:** метод не знімає паузу, а заново запускає трек з позиції `archive`. До того ж `music_load()` не скидає `archive`, тож позиція від іншого треку може «просочитись».

🟡 **`mixer.music.play(start=...)`** для MP3 позиціонує приблизно; для точного відновлення краще `mixer.music.pause()` / `unpause()` без «ручного архіву» там, де трек не змінюється.

🟡 `Music.__init__` одразу вантажить файл і не перевіряє помилки (на відміну від `Sound`, де є `try/except` з перевикиданням). Приберіть різнобій.

🟡 `create_channel` у `Sound` повертає `Channel`, який ніде не використовується — ок, але назва `play()` була б природніша.

---

## module/surface.py

🔴 **`py.WINDOWMAXIMIZED` — це тип *події*, а не прапорець вікна** ✔︎ (значення 32780). Передавання його в `set_mode(flags | mode)` додає випадкові біти до прапорців. Для вікна на весь екран використовуйте `py.FULLSCREEN | py.SCALED` (як і натякає закоментований рядок 67) або `py.RESIZABLE`.

🟠 **Можна прибрати всю ручну математику letterbox (`AdjustmentSubSurface`, `conf_width`, зсув миші).**
Зафіксуйте логічну роздільність (напр. 1920×1080) і дозвольте SDL масштабувати:

```python
screen = py.display.set_mode((1920, 1080), py.SCALED | py.RESIZABLE)   # або FULLSCREEN | SCALED
```
Тоді `mouse.get_pos()` вже у логічних координатах, `conf_width/conf_height` та їхні віднімання (`Mouse.mouse_get`, `settings_menu: _fon blit`) зникають, а всі координати можна задавати в пікселях цієї роздільності замість часток від `width`.

🔴 **`AdjustmentSurface.surface()` бере *останній* монітор зі списку:**

```python
for i in info:
    self.width = i.width
    self.height = i.height      # перезаписується на кожній ітерації
```
На двох моніторах вікно отримає розмір другого, а не основного. Залежність `screeninfo` не потрібна — є `py.display.get_desktop_sizes()`. Крім того, `get_monitors()` кидає виняток без дисплея.

🟠 **Розміри стають `float`.** `AdjustmentSubSurface.width = self.width * proponent_height` — дробове; `boot.screen` (рядок 153) потім передається в `ImageLoader(..., boot.screen)` і в `transform.scale`. У pygame-ce це проходить (обрізається), у класичному pygame — залежить від версії. Приводьте до `int` одразу.

🟡 `flags = py.DOUBLEBUF | py.HWSURFACE` — у pygame 2 `HWSURFACE` не має ефекту, `DOUBLEBUF` потрібен лише з `OPENGL`; разом із `SDL_RENDER_DRIVER=opengl` це цілком «карго-культ». `mode_ok` перевіряється, а результат майже не впливає.

🟡 Невикористані класи: `StandardSurface`, `SubSurface`. `ScrollingBG.__init__(speed: int)` — швидкість `float`. `ScrollingBG.moved_width = 1` — «магічне» початкове значення, що одразу перезаписується.

🟡 На Windows із масштабуванням DPI (125–150 %) розміри вікна й монітора можуть розійтись; зазвичай додають `ctypes.windll.user32.SetProcessDPIAware()` до `py.init()`.

---

## module/file_manager/config.py

🔴 **Шляхи працюють тільки на Windows** ✔︎.

```python
reserve_root = os.path.abspath(__file__).removesuffix("\\module\\file_manager\\config.py")
```
На Linux/macOS суфікс не збігається, `reserve_root` лишається повним шляхом до `config.py`, і `url_fixer("assets/x")` дає `.../config.py/assets/x` — ні картинки, ні звуки, ні мови не знайдуться, гра не запуститься.
Також `"AppData\\Local\\Temp" in reserve_root` — це евристика для PyInstaller onefile; правильний спосіб — `sys._MEIPASS`.

```python
import sys
from pathlib import Path

def _project_root() -> Path:
    if getattr(sys, "frozen", False):               # PyInstaller
        return Path(sys._MEIPASS)                   # type: ignore[attr-defined]
    return Path(__file__).resolve().parents[2]      # .../Aircraft

ROOT = _project_root()

def asset(*parts: str) -> str:
    return str(ROOT.joinpath("assets", *parts))
```
*Чому:* `pathlib` дає кросплатформність; `abspath(".")` залежить від поточної теки запуску (`python Aircraft/main.py` ≠ `cd Aircraft && python main.py`).

🟠 **Налаштування (`config.json`) пишуться в `assets/data` у теці гри.** У зібраному `.exe` (onefile) це тимчасова тека — усе зникне при закритті; в `Program Files` — немає прав на запис. Використовуйте користувацьку теку (`platformdirs.user_config_dir("Aircraft")`).

🟡 Клас `PathUrlFix` + `_debug_` (рядок з форматуванням, що рахується завжди) → достатньо функції/константи. Назва `url_fixer` — це не URL; `resolve_asset`.

---

## module/file_manager/json_handler.py

🟠 **Запис не атомарний.** `open(path, "w")` обрізає файл перед записом; крах/вимкнення живлення між цими двома моментами → порожній JSON. А далі `reader()` на `JSONDecodeError` **затирає файл значеннями за замовчуванням**, тож користувач втрачає прогрес.

```python
tmp = f"{path}.tmp"
with open(tmp, "w", encoding=encoding) as f:
    json.dump(data, f, indent=4, ensure_ascii=False)
os.replace(tmp, path)            # атомарно
```
А пошкоджений файл переіменуйте в `config.json.bak`, а не перезаписуйте.

🟠 **Немає валідації прочитаного.** `self.data.update(data)` приймає будь-що: якщо `"level": "abc"`, то `config.get_value("level", 0) >= 2` у `level_menu.py` впаде з `TypeError`. Перевіряйте типи/діапазони або використовуйте `dataclass` + `pydantic`/ручну перевірку.

🟠 **Булеві значення зберігаються як рядки `"True"/"False"`** і порівнюються через `check({"effect": "True"})` по всьому коду. Зберігайте `true/false` і читайте як `bool` — а `check({"k": v})` замініть на типізовані властивості:

```python
class Settings:
    effect: bool = True
    music: bool = True
    animation: bool = True
    language: Literal["EN", "UA", "RU"] = "EN"
    level: int = 1
```

🟠 **`CheckedDict.check` бере лише *першу* пару `dict`:** `key, value = next(iter(arg.items()))`. Передайте `{"a": 1, "b": 2}` — друга умова мовчки ігнорується; порожній `{}` → `StopIteration`. API «передай словник, а перевір лише один ключ» плутає; хай метод приймає `key, value`.

🟡 `reader()` логує `self.data` (старі дані), а не прочитані `data`. Анотація `get_value(self, arg_id: str, default: None)` означає «default завжди None»; `data.setter(new_data: str)` — теж невірний тип. Клас `Lib` — розмите ім'я (`FileBackedStore`?), `JsonReader`/`JsonWriter` зі статичними методами — це просто функції. `writer(args)` одночасно оновлює стан і пише — розділіть `set()` і `save()`.

---

## module/file_manager/loader.py

🔴 **Помилка завантаження ламає сам логер:**

```python
log.error(f"Image load error from {url}", e, exc_info=True, stack_info=True)
```
Другий позиційний аргумент `e` — це аргумент форматування, а плейсхолдера в рядку немає → `TypeError` усередині `logging` і `--- Logging error ---` у stderr ✔︎, а повідомлення втрачається. Варто `log.exception("Image load error from %s", url)`.

🔴 **При помилці об'єкт у неконсистентному стані:** `self.image = None`, але `self.size` і `self.obj` не задані → `get_size()` кидає `AttributeError`, а `_enemy.show()` (`game.py`) повертає `None`, і `blit(None, ...)` падає вже посеред гри. Краще одразу піднімати помилку (на старті, а не посеред рівня) або повертати яскравий placeholder:

```python
def load_image(path: str, size: tuple[int, int], alpha=True) -> py.Surface:
    try:
        img = py.image.load(path)
    except (FileNotFoundError, py.error) as exc:
        log.error("Cannot load %s: %s", path, exc)
        img = py.Surface(size); img.fill((255, 0, 255))      # видно, що чогось не вистачає
    img = img.convert_alpha() if alpha else img.convert()
    return py.transform.smoothscale(img, size)
```
🟠 `ImageLoader` не робить `convert()/convert_alpha()` — blit неконвертованих поверхонь у кілька разів повільніший. `bonus.jpg` взагалі без прозорості — бонус малюється прямокутником із фоном; перейдіть на PNG з альфою. Клас з методами `show()`, `get_obj()`, `get_size()` замінює одну функцію `load_image()`.

---

## module/file_manager/logger.py

🟠 **100 рядків копіпасти навколо `logging`.** Кожен метод (`info/debug/error/...`) повторює 9-рядкову сигнатуру, щоб викликати те саме, що й стандартний `Logger`. Те, що стандартний `getLogger` вміє з коробки, пишіть не руками:

```python
import logging
from logging.handlers import RotatingFileHandler

log = logging.getLogger("aircraft")

def setup_logging(log_dir: Path, level=logging.INFO) -> None:
    handler = RotatingFileHandler(log_dir / "aircraft.log", maxBytes=1_000_000, backupCount=3, encoding="utf-8")
    handler.setFormatter(logging.Formatter("[%(asctime)s] %(levelname)-8s %(name)s: %(message)s"))
    log.setLevel(level); log.addHandler(handler)
```

🔴 **Обгортки ламають `stacklevel`:** значення за замовчуванням `1` вказує на `logger.py`, а не на місце виклику (з `%(filename)s`/`%(funcName)s` у лозі завжди був би `logger.py`). Тут формат без імені файлу, тому не помітно, але це пастка. Власний `getLogger` цієї проблеми не має.

🟠 **Лог-файл на кожен запуск + безмежне накопичення.** Файл створюється з міткою часу при імпорті модуля; `delete_log()` ніхто не викликає, тож `assets/Logs` росте нескінченно (і лежить усередині теки з ассетами). Рівень `DEBUG` захардкоджений. Використайте ротацію та рівень із конфігу/аргумента `--debug`.

🟠 **Прапорець `danger` (змінює `warning/error/critical/exception`) — прихований стан,** який «мав би» вирішувати, видаляти лог чи ні. Видалення логу «якщо все було добре» — сумнівна ідея: саме коли користувач каже «воно іноді глючить», логу вже немає.

🟡 `logging.basicConfig(...)` на рівні імпорту модуля змінює корінний логер для *всього* процесу, включно з бібліотеками.

---

## module/UI/Text.py

🟠 **Виклик методу іншого класу з «чужим» `self`:**

```python
def draw_text(self, text, x, y, color=(0,0,0), rect="topleft"):
    DrawText.draw_text(self, text, x, y, self.font, color, rect)   # self — це Text, не DrawText
```
Це працює лише тому, що в `text.py` випадково є поле `surface`; кеш (`_cache_key`, `text_obj`) пишеться прямо в екземпляр `text.py`. Використовуйте композицію: `self._drawer = DrawText(surface)`.

🟠 **`Text.set_language()` встановлює `self.lang = <dict>`,** хоча решта коду очікує об'єкт `LanguageSetter` з `.get_language()` → будь-хто, хто його викличе, отримає `AttributeError`. Метод не використовується — видаліть або виправте.

🟠 **Дві базові «міксин»-класи `StandardText` + `TriggerText`** з методами, що відрізняються лише одним `if`. Один клас `Translator` з `t(key)` та `t_bool(flag, key_on, key_off)` читається значно простіше, ніж `set_change_text({"effect": "True"}, "8", "9")`.

🟡 `Font`: `__initial_font__` — подвійне підкреслення з обох боків зарезервоване для Python (PEP 8: не вигадуйте власні dunder-імена), так само `__rect__update__` в `button.py`. Назвіть `_load()`/`_update_rect()`. Модуль `text.py` — ім'я файлу з великої літери; PEP 8 → `text.py`. Тривіальні геттери (`get_size`, `get_name`, `get_bold`) у Python не потрібні — публічні атрибути.

---

## module/UI/render.py

🔴 **`print(text)` у `DrawTextExp.draw_text` (рядок 72)** ✔︎ — налагоджувальний вивід у консоль при кожному перерахунку тексту кнопки (і щоразу під час анімації, бо змінюються координати → змінюється ключ кешу).

🔴 **Параметр `font` ігнорується.** `DrawTextExp.draw_text(button, text, x, y, font, color, rect)` рендерить `self.text.font`, а не `font`. Слідом — 🔴 **колір тексту кнопок завжди чорний:** `ButtonCollector.get_text` викликає `self.draw_text(btn, text, x, y, color, rect=rect)` — `color` потрапляє на місце `font` (позиційно), а справжній параметр `color` лишається значенням за замовчуванням. Ховається це саме тим, що `font` не використовується.

```python
# button.py :: get_text
self.draw_text(btn, text, x, y, self.text.font, color, rect=rect)
# render.py
button.text_obj = font.render_font().render(str(text), True, color)
```

🔴 **`Rectangle.draw_object`: `border_radius` ніколи не діє** ✔︎.

```python
py.draw.rect(self.surface, color, self.rect, border, border_radius,
             radius, radius, radius, radius)       # radius=50 за замовчуванням
```
Аргументи `border_*_radius` мають пріоритет над `border_radius`, тому вказаний у викликах `round(self._buttons[name].button_radius)` і `10` ігнорується — завжди «50, обмежено половиною висоти» (у тесті прямокутник із `border_radius=0, radius=50` має заокруглений кут). Це також робить «заливку при наведенні» й «рамку» однаковими за формою тільки випадково.
Виправлення: прибрати параметр `radius`; та ще вирівняти радіуси заливки й рамки (зараз `button_radius` для заливки і `10` для рамки — після виправлення вони розійдуться, тож оберіть одне значення).

🟠 **Кеш одного елемента:** `getattr(self, "_cache_key", None)` + `text_obj` по одному на об'єкт. Для тексту, що змінюється (FPS) — рендериться кожного кадру; для багатьох однакових рядків — зайві рендери. Достатньо `functools.lru_cache` на `(font, text, color)`.

🟡 Невідомий `rect` («`center`», «`topright`») мовчки лишає текст у `(0, 0)`. Замість ланцюжка `if/elif` — `setattr(text_rect, anchor, (x, y))` (pygame приймає `topleft`, `center`, `midtop`, …) або `Literal` у сигнатурі. Блоки `if/elif` продубльовані у `DrawText` та `DrawTextExp`.

🟡 `Line.draw_object` викликає `py.draw.aaline(..., width)`. У **pygame-ce** п'ятий аргумент — `width`, але в класичному **pygame 2.x** — `blend`, і там товщина лінії завжди 1 px (вказане `round(0.001 * width)` не має ефекту). Якщо потрібна товщина — `py.draw.line(surface, color, p1, p2, width)`.

---

## module/UI/button.py

🔴 **`AnimationMove.__init__` і `DrawTextExp.__init__` не викликаються** (`ButtonCollector.__init__` не викликає `super().__init__`). `move_status` існує лише тому, що `moved()` виставляє його при першому ж виклику — якщо хтось прочитає `button_p.move_status` раніше (напр. `_button_4_callback_` до `_button_get()`), буде `AttributeError`. Те саме з `_move_to_x`, `func1`, `func2`, `times`, `_cache_key`, `text_obj` — вони створюються «на льоту» ззовні (`set_object`). Визначте їх у `__init__` кнопки (датаклас `Button`).

🟠 **Успадкування заради ізольованих методів:** `ButtonCollector(AnimationMove, DrawTextExp)` — «колекція» кнопок водночас є аніматором і рендерером тексту. Це складно розуміти й тестувати. Простіший варіант:

```python
@dataclass
class Button:
    rect: py.FRect          # або Vector2 + size
    key: str                # ключ локалізації
    on_click: Callable[[], None]
    hovered: bool = False

class Menu:
    def __init__(self, buttons: list[Button]): ...
    def handle(self, event): ...     # вхідні дані
    def update(self, dt): ...        # анімація
    def draw(self, surf): ...        # малювання
```
У `callback()` зараз змішані три речі: перевірка наведення, обробка кліку і малювання (воно ще й малює двічі: заливку, а потім рамку поверх). Розділення на `handle/update/draw` — стандартний шаблон для ігрових UI.

🟠 **`ButtonCollector.callback(..., bool_custom=True)`** — порівняння `== bool_custom` дозволяє «спрацювати, коли курсор поза кнопкою». Незрозуміло навіщо, ніде не використовується.

🟠 **Подвійна ініціалізація в `CanvasButton`:** `ButtonBase.__init__(self)` + `super().__init__(...)` (який знову викликає `ButtonBase.__init__`). `ButtonInfo` має поля на рівні класу (`size = size_x, size_y`) — вводить в оману, а `self.id = self.button.__hash__()` нічого не робить корисного (id не використовується). Використайте `@dataclass`; вісім однотипних властивостей `ButtonBase` (`x`, `y`, `size`, … getter+setter) — теж зайвий код.

🟡 **Сигнатури з типами замість значень:** `size: tuple = (float, float)` — значення за замовчуванням — *кортеж із двох типів*, а не чисел. Використайте `size: tuple[float, float]` без значення.

🟡 `controller()` (`return button.set_font()`) — метод, який не може працювати (немає `set_font` у `ButtonModify`) і не використовується; `remove(button_id)` приймає ім'я, а називається `id`.

🟡 `round(x)` у `set_object` для координат, що потім анімуються як `float` — втрачається точність; та `add_coord` теж округлює.

---

## module/UI/animation.py

🔴 **Параметр `milliseconds` насправді — секунди, і анімація залежить від частоти кадрів.**

```python
name.times = 60 * milliseconds     # milliseconds=0.5 → 30 кадрів
```
Виклики `moved(..., 0.5)` передають «0.5» як «мілісекунди»; результат «0.5 сек при 60 FPS» — на 30 FPS це вже секунда. Замініть на час і `dt`:

```python
def moved(self, btn, x, y, duration: float = 0.5):   # секунди
    btn._t, btn._duration = 0.0, duration
    btn._from, btn._to = Vector2(btn.x, btn.y), Vector2(x * W, y * H)

def update(self, btn, dt):
    btn._t = min(btn._t + dt, btn._duration)
    k = btn._t / btn._duration if btn._duration else 1
    btn.pos = btn._from.lerp(btn._to, ease(k))      # + плавність
```
Ще плюс: цільова позиція досягається *точно* (зараз при накопиченні `x += step` можливі розбіжності на ±1 px через float→int у `Rect`).

🔴 **`Resizable` — нерабочий і невикористаний код.** `round(pixel_x_size * self.size_config)` — множення `tuple` на `float` (`TypeError`); у `animation_resize` `(size + step) * size_config` перемножується кожного кадру (експоненційний ріст); `milliseconds / 100` — ще одна різна «одиниця». Видаліть, поки не знадобиться.

🟠 **`set_func(name, func1, func2)` використовує глобальний `event.task.status` як «замок»:** якщо якась анімація не дійшла до кінця, `status` лишається `True`, і наступні `set_func` мовчки *нічого не роблять*. Передавайте колбек завершення прямо в анімацію (`on_done`).

🟡 Закоментований код (рядки 34, 36, 50). `self.text = None` в `AnimationMove` — «зайве поле», яке реально заповнює `ButtonCollector`.

---

## menu/game.py

🔴 **Перемога не завершує гру** (рядки 175–178):

```python
if scores >= max_score:
    if not boot.config.check(level):
        boot.config.writer(level)
    _game_work = False          # ← нова змінна, яка нічого не змінює
```
Гравець набирає потрібні очки, прогрес зберігається, але цикл `while GameCache.work` продовжується до першого зіткнення. Виправлення: `GameCache.work = False` (або `return Result.WIN`), показати екран «Рівень пройдено». Бажано також показати екран поразки: зараз після зіткнення гра миттєво вертається в меню без повідомлення.

🔴 **Проходження *раннього* рівня знижує збережений прогрес.**
`check(level)` порівнює на рівність: якщо збережено `level = 3`, а ви проходите рівень 1 (`{"level": 2}`), то `check` дає `False` → записується `2`, і рівні 3 стають закритими.

```python
new_level = level["level"]
if new_level > boot.config.get_value("level", 1):
    boot.config.writer({"level": new_level})
```
Тут же: `3.1` як «усе пройдено» — float-хак. Тримайте `unlocked_levels: int` і окреме `completed: bool`.

🔴 **Таймери ніколи не вимикаються.** `py.time.set_timer(enemy_spawn, ...)` та два інші запускаються при кожному старті гри, і не скасовуються при виході — події `ENEMY_EVENT`, `CHANGED_IMG`, `BONUS_EVENT` продовжують сипатися в чергу в меню (воно їх просто викидає). При повторному запуску з іншим `enemy_timer_spawn` старий таймер замінюється, але після завершення гри вони «висять». Завжди скасовуйте в `finally`:

```python
try:
    ...
finally:
    for ev in (enemy_spawn, change_img, create_bonus):
        py.time.set_timer(ev, 0)
```
Паралельно: під час паузи (ESC → options) таймери не зупиняються.

🔴 **Швидкість гравця усікається до цілого, а на малих вікнах дорівнює нулю** ✔︎. `_player_rect.move(0, _player_speed)` — `Rect` цілочисельний; `0.0018 * width` = 3.456 → рухається на 3 px, а при ширині < 556 px — на 0 (гравець взагалі не рухається). Зберігайте позицію як `pygame.Vector2` (або `py.FRect` у pygame-ce 2.5+) і округлюйте лише для малювання:

```python
self.pos += direction * self.speed * dt
rect = self.image.get_rect(center=self.pos)
```
До речі, межі: `not _player_rect.bottom >= boot.height` перед рухом дозволяє заступити за край на величину кроку — краще `rect.clamp_ip(screen_rect)`.

🔴 **Рух залежить від частоти кадрів, а не від часу.** `bonus.y += 2`, `enemy.x -= speed`, швидкість гравця — в «пікселях за кадр»; у грі FPS = 90, у меню 60. На слабшому ПК гра сповільнюється. Використовуйте `dt = clock.tick(fps) / 1000` і швидкості в px/с. Те ж стосується швидкості ворога: вона **не масштабується** під роздільність (`randint(speed_w1, speed_w2)` у пікселях), а гравець — масштабується (`0.0018 * boot.width`), тож складність залежить від розміру вікна.

🟠 **Стан гри в глобальних змінних модуля** (`_player`, `_player_rect`, `_player_speed`, `global ...`), хоча функція `source()` довжиною 140 рядків і «вкладені функції» вже ознака, що час мати класи:

```python
@dataclass
class Level:  speed_range: tuple[int, int]; spawn_ms: int; goal: int; id: int

class Player: ...        # pos, speed, image, update(dt, keys)
class Enemy(py.sprite.Sprite): ...
class GameScene(Scene): ...
```
Рівні в `level_menu.py` задаються «магічними» кортежами `source(3, 7, ENEMY_EVENT, 1500, {"level": 3.1}, enemy_timer_spawn=2000)` — заведіть `LEVELS = [Level(...), ...]`. До речі, ціль 1500 очок при одному бонусі кожні 2.5 с — це більше години гри (рівень 2: 300 очок ≈ 12 хв) — перевірте баланс.

🟠 **Дрібні проблеми логіки:**
- Ворог з'являється з `y = randint(0, height)` — може бути наполовину за нижнім краєм; потрібно `randint(0, height - enemy_h)`. Бонус — `x` до `width`, тобто може з'явитись за правим краєм.
- Магічне `-200`, `+300`, `-1000` не масштабуються; умова `if enemy.left >= -200` вкладена так, що при зіткненні ворог просто не додається назад, а решта кадру малюється як ні в чому не бувало. Простіше: `enemies = [e for e in enemies if e.right > 0]` і окремий цикл для зіткнень.
- `pressed_keys = py.key.get_pressed()` викликається **до** `event_pool()` — стан клавіатури на кадр старіший. Перенесіть після обробки подій.
- `os.listdir(IMGS_PATH)` вантажить *усі* файли теки (`Thumbs.db`, `.DS_Store` → виняток) і сортує лексикографічно (`player10` перед `player2`). Використайте `sorted(Path(...).glob("player*.png"))` + натуральне сортування.
- Вкладені списки `[img, rect, speed]` (`enemy[0]`, `enemy[1]`, `enemy[2]`) — нечитабельно; `py.sprite.Sprite`/`dataclass`.
- Видалення елементів: `enemies.clear(); enemies.extend(enemies_to_keep)` — замініть зрізом `enemies[:] = [...]`.
- `ENEMY_EVENT`, `BONUS_EVENT`, `CHANGED_IMG` створюються на імпорті, але `level_menu` ще й передає `ENEMY_EVENT` у `source()` як параметр — зайве.
- Блоки, що відкривають `options()` по ESC, вимагають `scene.set_current_scene(options)` і `GameCache.work = options()`; тобто викликають сцену двічі різними способами.

🟡 Невикористані імпорти/змінні: `ScrollingBG` створюється заново при кожному запуску; `_bg_speed_`, `change_img` при єдиному кадрі гравця (`player1.png`) нічого не анімують.

---

## menu/level_menu.py

🔴 **`source(...)` запускається прямо всередині колбека кнопки,** тобто вкладений ігровий цикл усередині `draw_menu_buttons()` усередині циклу меню. Це ламає ідею сцен (навіщо тоді `SceneManager`?) і мусить компенсуватися «`boot.set_fps(60)` після повернення». Повертайте з колбека наступну сцену / `scenes.push(GameScene(level))`.

🔴 **Заблокований рівень поводиться так само, як доступний:** при натисканні на «Level 2», коли рівень не відкрито, програється звук кліку, нічого не відбувається і кнопка виглядає як звичайна. Малюйте заблоковані кнопки сірими й без звуку кліку; звук кліку (рядок `boot.config.check({"effect": "True"}, boot.clicks)`) виконується **до** перевірки доступності.

🟠 **Рівні 2 та 3 дублюють код:** три `_button_N_callback_` і три таблиці — зробіть цикл по `LEVELS`:

```python
for i, lvl in enumerate(LEVELS):
    button = Button(f"level.{lvl.id}", enabled=lvl.id <= unlocked, on_click=lambda l=lvl: scenes.push(GameScene(l)))
```

🟠 **`_button_get`/`_button_hide`/`draw_menu_buttons`/`exit_*` повторюються дослівно** у `main_menu.py`, `language_menu.py`, `level_menu.py` (відрізняються лише набором кнопок). Винесіть у базовий клас `ButtonMenu` (див. `main_menu.py`).

🟡 Для заголовка екрана береться `boot.standard_text.set_base_text("11")`, а малюється `boot.big_text` — змішування двох об'єктів `text.py`.

---

## menu/main_menu.py

🟠 **Базовий клас замість трьох копій меню.** `_button_hide()` та `_button_get()` — по чотири майже однакових виклики; у `language_menu.py` та `level_menu.py` вони ідентичні. Достатньо:

```python
class ButtonMenu(Scene):
    BUTTONS: tuple[tuple[str, Callable, str], ...] = ()

    def _slide(self, x: float):
        for name, *_ in self.BUTTONS:
            self.ui.moved(self.ui.get(name), x, None, 0.4)

    show = lambda self: self._slide(0.032)
    hide = lambda self: self._slide(-0.22)
```

🔴 **`_button_1_callback_` / `_button_2_callback_` / `_button_3_callback_` змішують «що зробити» з «як закрити меню»:** `set_current_scene(level)` + `set_func(button_1, exit_game)` + `_button_hide()` — три кроки, порядок яких критичний; зміна одного ламає навігацію (див. зауваження про `Task` і `SceneManager`). Після переходу на стек сцен це буде один рядок: `scenes.push(LevelMenu(ctx))`.

🟠 **Різна обробка `QUIT`:** тут `MainMenuCache.work = False` (чесне завершення), в інших меню — `py.quit(); sys.exit()` (різкий вихід посеред вкладених циклів). Одна політика: `QUIT` → `SceneResult.QUIT` → стек розгортається до кінця.

🟡 Невикористаний імпорт `ImageLoader`; закоментовані `surface = ...` (рядки 126–127).

---

## menu/language_menu.py

🔴 **Мертвий код прокрутки:** `scroll_y`, `sf`, `-0 <= (sf+scroll_y) <= 200`, закоментовані `add_coord(...)` ×4 — змінні обчислюються, але нічого не роблять. `-0` — не помилка, але явно сліди експерименту.

🟠 **Три однакові колбеки** `_button1/2/3_callback_` → один параметризований:

```python
def _make_set_language(code: str, pack: LanguageCreated):
    def cb():
        boot.config.check({"effect": "True"}, boot.clicks)
        if not boot.config.check({"language": code}):
            boot.config.writer({"language": code})
            boot.active_language.set_language(pack.language)
    return cb
```
(і дані про мови — таблиця `LANGUAGES = {"EN": ..., "UA": ..., "RU": ...}`; `bootstrap` теж можна спростити: три змінні `ENGLISH/UKRAINIAN/RUSSIAN` + `checking_typical_language(*args)`.)

🟠 **Кнопка «Назад» підписана ключем `"6"` — «Exit».** Додайте окремий ключ `"back"`; «Exit» у підменю вводить в оману (не виходить з гри).

🟡 Невикористаний імпорт `ButtonCollector`; закоментовані `surf_m`, `s.fill(...)`, `set_config(...)`.

---

## menu/settings_menu.py

🔴 **Екран налаштувань не перемальовує тло,** тож усе (гра/меню під ним, заливка наведеної кнопки, текст із згладжуванням) накопичується на тій самій поверхні. Тло-вуаль `_fon` блітиться лише перші ~9 кадрів (анімація «fade»), потім — ні; заливка при наведенні (`draw_object(..., 0, ...)`) не стирається після того, як курсор пішов, а текст з антиаліасингом «товстішає» з кадрами. Тут я не міг запустити вікно інтерактивно, тож це висновок із коду (картина малювання без `fill`/повторного `blit` фону), але схема нестабільна. Стандартне рішення — зняти знімок на вході й малювати його щокадру:

```python
backdrop = boot.main_surface.copy()
while running:
    boot.main_surface.blit(backdrop, (0, 0))
    boot.main_surface.blit(dim_overlay, (0, 0))      # alpha береться з прогресу анімації
    ...
```
Тоді ж `animation_fon` перестає мати «приховану» залежність від того, що було намальовано перед викликом.

🔴 **`options()` повертає `bool` (`False` — «вийти з гри») і той самий результат ігнорується, коли викликається як `Task`.** У `game.py` `GameCache.work = options()`, у `main_menu.py` — `button_p.set_func(..., options, exit_game)`: ті ж функції мають два різні «протоколи» повернення. Замініть на `SceneResult` (див. вище).

🟠 **Налаштування «Effect» вмикається по-іншому, ніж решта:**

```python
def _button1_callback():
    if boot.config.check({"effect": "True"}):
        boot.clicks()                              # озвучується вимкнення
        boot.config.writer({"effect": "False"})
    else:
        boot.config.writer({"effect": "True"})     # вмикання — без звуку
```
Логіка зрозуміла, але три перемикачі (effect/music/animation) пишуться руками; зробіть `toggle(key)` у `Settings`:

```python
def toggle(self, key: str) -> bool:
    self.data[key] = not self.data[key]; self.save(); return self.data[key]
```

🟠 **`_fon = ImageLoader("assets/pictures/fon_.png", boot.screen).show()` на імпорті** (разом із `_surfM_`, `button_p`, `lines`) — те ж, що в `game.py`: побічні ефекти й залежність від `boot` на рівні модуля.

🟠 **Кнопки використовують `button_p` зі своїми координатами, а інші меню — спільний `boot.button_p`:** два незалежні екземпляри з однаковими іменами `button_1..4` — легко переплутати; назвіть за призначенням.

🟡 `CoordinateOptions` із геттерами/сеттерами для двох чисел — `NamedTuple("Point", x, y)`. `try/except/else` з `return` в `else` — незвично: `return` краще після блоку; `else` тут зайвий. Наприкінці — `boot.GLOBAL_EVENT.scene.close_scene()` і скидання `SettingsCache.work` у `else`, тобто при виняткові прапорці лишаються «брудними».

---

## assets/language/*.json

🟠 Ключі однакові в усіх трьох файлах (перевірив скриптом — розбіжностей немає, 14 ключів), це добре. Поліпшення — у семантичних іменах (див. `language.py`) і в додаванні тесту, який перевіряє паритет ключів та відсутність «сирих» ключів у UI:

```python
def test_language_files_have_same_keys():
    keys = [set(json.load(open(p, encoding="utf-8"))) for p in LANG_FILES]
    assert all(k == keys[0] for k in keys)
```

🟡 Зайві пробіли в кінці рядків (`"Language", `) — зніміть форматером; `"1": "Settings"` в json vs `"Options"` у `language.py` — розбіжність слів («Options» мертвий словник).

---

## ANOTHER

**1. Структура репозиторію та інструменти**
- 🟠 У архіві лежать `__pycache__/*.cpython-314.pyc` — додайте `.gitignore` (`__pycache__/`, `assets/Logs/`, `assets/data/`, `*.log`, `.venv/`).
- 🟠 Немає `requirements.txt` / `pyproject.toml`, README та вказівки версії Python. Із коду: Python ≥ 3.10 (`X | Y` у типах), залежності `pygame`/`pygame-ce` і `screeninfo` (останню можна прибрати, див. `surface.py`). Вкажіть конкретно **pygame чи pygame-ce** — вони відрізняються (напр. `aaline`, `FRect`).

```toml
[project]
name = "aircraft"
requires-python = ">=3.11"
dependencies = ["pygame-ce>=2.5"]
[tool.ruff]
line-length = 100
```
- 🟠 Додайте `ruff` (лінт + форматування), `mypy`/`pyright` (зараз анотації є, але частина невірні: `-> None` для полів-функцій, `default: None`, `int` замість `float`) і `pre-commit`. Ruff одразу знайде невикористані імпорти й закоментований код.

**2. Тести** — зараз проєкт нетестований, бо все залежить від глобального `boot`. Після відокремлення логіки легко покрити без вікна (`SDL_VIDEODRIVER=dummy`):
- `JsonWorker`/`Settings`: читання, пошкоджений файл, міграція, атомарний запис;
- `Task`/`SceneManager`: порядок виконання, вкладені задачі (знайдений баг `get_tasks`);
- прогрес рівнів (баг зниження прогресу);
- паритет ключів у JSON-локалізаціях;
- `Level`-налаштування (цілі, швидкості).

**3. Узгодженість імен та мови**
- Модулі: `constants.py`, `text.py`, `UI/` → `constants.py`, `text.py`, `ui/` (PEP 8: пакети й модулі — `lowercase`).
- Класи/поля: `GLOBAL_EVENT` (константа, що насправді екземпляр і змінюється), `Lib`, `PathAsset`, `Cache`-класи; приватні `_player`, `_enemy` — глобальні змінні модуля.
- Коментарі й повідомлення про помилки частково українською, частково англійською, частково з граматичними помилками (`"to way"`). Оберіть одну мову для коду/логів (зазвичай англійська), а українську залишайте для користувацького UI.

**4. Збірка та поширення**
- Використовується PyInstaller-подібна логіка шляхів (`AppData\\Local\\Temp`) без файлу збірки. Додайте `.spec`/скрипт збірки, `--add-data "assets;assets"`, і перевірте на Windows/Linux. Дані користувача (`config.json`, логи) тримайте поза бандлом (`platformdirs`).
- MP3-музика на 4.7 МБ — для swap/streaming ок, але `mixer.music` з OGG має стабільнішу підтримку `start=` і менші затримки зацикленості; розгляньте перетворення.

**5. Геймплей / ідеї (не помилки)**
- Екрани «Game Over» / «Level complete» із підсумком очок і кнопками «Retry / Меню».
- Пауза, що зупиняє таймери та ігровий час (зараз ESC лише відкриває налаштування, а ворогів/бонуси продовжує планувати).
- Слайдер гучності замість `Music: On/Off` + окремо гучність ефектів.
- Збереження рекордів (best score на рівень) в тому ж JSON.
- Керування: окрім стрілок — WASD і геймпад (`py.joystick`); відображення поточних підказок керування в меню.
- Сповіщення про відсутній ассет на старті (перелік потрібних файлів) замість падіння посеред гри.
- Заміна пулу `randint`-ворогів на `py.sprite.Group` + `spritecollide`/`mask` для влучнішої колізії (зараз — `colliderect` по прямокутнику спрайта, тому «нечесні» зіткнення з прозорими кутами).

**6. Безпека і надійність**
- Критичних вразливостей (мережа, `eval`, десеріалізація) немає: ввід лише з локального JSON. Єдиний практичний ризик — довіра до `config.json` без валідації (див. `json_handler.py`) та лог-файл, що росте без обмеження.
- Усі `except Exception: log.exception; raise` у меню можна замінити одним глобальним обробником + `sys.excepthook`, щоб користувач бачив діалог «сталася помилка, лог: …» замість миттєвого закриття вікна.

---

**Рекомендований порядок робіт:**
1. Виправити 🔴-помилки (≈ 1 вечір): `config.py`, `Task.get_tasks`, `_game_work`/прогрес, `set_fps`, колір/`print`/радіус у `render.py`, `loader.py`, `WINDOWMAXIMIZED`.
2. Прибрати побічні ефекти на імпорті та `boot` як глобальний синглтон → `AppContext` із малих сервісів, передача в сцени.
3. Замінити `SceneManager`/`Cache`/`Task` на стек сцен із `SceneResult`; об'єднати три копії меню в `ButtonMenu`.
4. `dt` для руху й анімацій, `Vector2` замість цілого `Rect` для позицій.
5. `pyproject.toml`, `ruff`, `pytest`, `.gitignore`, прибрати мертвий код (`Resizable`, `StandardSurface`, `SubSurface`, закоментований код).
