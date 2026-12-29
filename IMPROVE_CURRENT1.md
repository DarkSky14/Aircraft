# IMPROVE_CURRENT.md — стан після перевірки `src.zip` (27.12.2026)

Я перечитав увесь `src/Aircraft` (≈2450 рядків), звірив його з `SUCCESS.md` та з попереднім `IMPROVE_CURRENT.md` і перевірив сумнівні місця запуском невеликих скриптів (pygame-ce 2.5.9, Python 3.13, `SDL_VIDEODRIVER=dummy`). Гру цілком (з вікном і звуком) я не запускав, тож усе, що стосується вигляду на екрані, — висновок із коду.

**Позначки:** ✅ виправлено · ❌ відкрито · 🆕 нове (виникло після змін) · 💬 відповідь на ваше заперечення · 🔴 помилка · 🟠 покращення · 🟡 дрібниця

Це **заміна** попереднього `IMPROVE_CURRENT.md`: тут лише те, що лишилось, плюс нові знахідки. Код-приклади до старих пунктів у вашому попередньому файлі лишаються чинними, тому тут вони скорочені до одного рядка.

---

## 0. Перевірка `SUCCESS.md` — що справді виправлено

| Пункт | Статус | Коментар |
|---|---|---|
| `game.py`: перемога завершує гру | ✅ | `GameState.work = False` на місці `_game_work` |
| `game.py`: прогрес не знижується | ✅ | `get_value("level", 0) < level.get("level")`; хак `3.1` прибрано, дефолт `level = 0` |
| `config.py`: шляхи на Linux/macOS | ✅ | `Path(__file__).parents[2]` — перевірено, `url_fixer` дає правильний шлях. Лишилась мертва гілка, див. §3 |
| `Task.get_tasks()` | ✅ | `pending, self.tasks = self.tasks, []` |
| `mouse_button_down()` лише лівою | ✅ | `left_click()` |
| `set_fps()` `NameError` | ✅ | замінено на `FrameClock`; дрібниці див. §1.7 |
| `main.py`: коректний вихід | ✅ (частково) | `try/except/finally: py.quit()` є. Чотири однакові `try/except … raise` у меню **лишились** — тепер зайві |
| `sys.path` від `__file__` | ✅ | `main.py`/`__main__.py` → `parent.parent` (= `src/`), `menu/*` → `parents[2]` (= `src/`). Усе коректно, запуск окремих файлів працює |
| `constants.py`, `Color.RED = (255,0,0)`, `click_open_1` видалено | ✅ | `effect_game` усе ще ніде не використовується |
| `core/metadata.py` → `Aircraft/__init__.py` | ✅ | див. §1.5: версія тепер у двох місцях |
| `language.py`: дубль `English` прибрано, f-рядок, назва методу | ✅ | але з регресією, див. §1.1 |
| Семантичні ключі локалізації (`"start"`, `"exit"`…) | ✅ | усі три JSON мають однакові 14 ключів |
| Шрифти з `.ttf` | ✅ | але див. §1.4 (ліцензія Georgia) |
| `print()` у `render.py` | ✅ | закоментовано |
| README у UTF-8 | ✅ | тепер ASCII, `readme = "README.md"` читається |
| `ui/`, `text.py`, `constants.py` — імена в нижньому регістрі | ✅ | |

---

## 1. 🆕 Нові проблеми, які з'явились після змін

### 1.1 🔴 `LanguageSetter` без запасної мови → `AttributeError` при першому ж малюванні
`language.py`: `self._basic = None`, а `search_and_set_language` залишає `None`, якщо код мови з `config.json` не збігся з жодним (`"FR"`, помилка в ручному редагуванні, видалений файл мови…). Після цього `StandardText.set_base_text` робить `None.get(...)` — перевірено:

```
unknown language -> AttributeError 'NoneType' object has no attribute 'get'
```
Раніше цю роль виконував вбудований словник `English`; його прибрали, а заміни немає. Виправлення — завжди мати англійську як запас, причому **по ключу**, а не «все або нічого»:

```python
class LanguageSetter:
    def __init__(self, config, fallback: dict):
        self._fallback = fallback
        self._basic = fallback

    def set_language(self, obj: dict):
        self._basic = obj or self._fallback

    def tr(self, key: str) -> str:
        return self._basic.get(key) or self._fallback.get(key, key)
```
Тоді відсутній ключ в `ukrainian.json` покаже англійський текст, а не `"settings"`.

### 1.2 🔴 `Font` після переробки: публічні методи зламані (поки що «сплять»)
`text.py` тепер приймає `py.font.Font`, `Font` або кортеж. Перевірка:

| Виклик | Результат |
|---|---|
| `Font(py.font.Font(ttf, 30)).get_size()` | повертає **метод** `<built-in method size …>`, а не 30 (`font.size` у pygame — це функція виміру тексту, не розмір шрифту) |
| `Font((None, 20, True))` | `size = 0` (кортеж розбирається `match count`, тому застосовується лише *останній* елемент) |
| `Font((None, 20)).copy_font()` | `size = 0` |
| `Font(Font(...))` | `TypeError: 'builtin_function_or_method' object cannot be interpreted as an integer` |

У грі ці гілки зараз не викликаються (`Text.set_font` лише присвоює об'єкт), тому нічого не падає. Але `set_font()`/`copy_font()`/`set_size()` завжди перестворюють шрифт через `SysFont(name, size)` — тобто **вже завантажений TTF підміниться системним** (у моєму запуску: `UserWarning: The system font 'Noto Sans' couldn't be found`, бо `font.name` — це назва родини, а не шлях).

Найпростіше — прибрати обгортку зовсім і зберігати файл + розмір:

```python
@dataclass(frozen=True)
class FontSpec:
    path: str | None
    size: int
    def load(self) -> py.font.Font:
        return py.font.Font(self.path, self.size)
```
Якщо обгортка потрібна — `Font.__init__(self, path, size)` і `render_font()` повертає `py.font.Font(path, size)`; жодних `SysFont`.

### 1.3 🟠 `core/layout.py` — чернетка, що не імпортується
Файл звертається до `width` і `height`, яких там немає (`NameError: name 'width' is not defined` — перевірено), і ніде не імпортується. Магічні числа в `bootstrap.py` та меню лишились на місці. Зробіть константи частками, а множення виконуйте там, де відомий розмір вікна:

```python
# layout.py
MENU_BUTTON_X = -0.22          # частка ширини
MENU_BUTTON_Y = 0.289          # частка висоти
MENU_BUTTON_SIZE = (0.22, 0.041)
BUTTON_GAP = 0.0132
BUTTON_GAP_EXIT = 0.033
VERSION_POS = (0.88, 0.889)
BIG_FONT = 0.0473; BASE_FONT = 0.0276; GAME_FONT = 0.0324; VERS_FONT = 0.0263
# bootstrap: BIG_TEXT = FontSpec(path, round(layout.BIG_FONT * height))
```
Зараз `BIG_FONT_SIZE = 0.0473 * height` у файлі вже «множена» величина, яку потім довелося б ще раз множити.

### 1.4 🔴 (юридичне) Шрифт Georgia у репозиторії з GPL-3.0
У `assets/font/` лежать `georgia.ttf`, `georgiab.ttf`, `georgiai.ttf`, `georgiaz.ttf`. Georgia — пропрієтарний шрифт Microsoft; зазвичай ліцензія дозволяє користуватись ним на ПК, але **не поширювати файли** в репозиторії/збірці. Я не юрист і текст ліцензії не перевіряв — варто перевірити самому, але ризик реальний (особливо якщо репозиторій публічний на GitHub, який ви вказували в README). Виходи:
- Gelasio — вільний (OFL) шрифт, метрично сумісний з Georgia; майже заміна «один в один»;
- або Noto Serif / Source Serif (OFL).
Для Noto Sans (OFL) покладіть поруч `OFL.txt` — умови ліцензії вимагають постачати її з шрифтом. Якщо `georgia*.ttf` уже пішли в історію git, їх краще вилучити з історії теж. Також `georgiab/i/z` не використовуються — завантажується лише `georgia.ttf`.

### 1.5 🟠 Збірка: `pyproject.toml` і `buildozer.spec`
- `dynamic = ["version"]`, але немає ні `[build-system]` (закоментований), ні джерела версії, тож `pip install -e .`/`uv build` не знають, звідки брати версію. Для `uv_build`/`hatchling` треба вказати файл: наприклад `[tool.hatch.version] path = "src/Aircraft/__init__.py"`. Найпростіше — тримати `version = "0.3.0"` лише в `pyproject.toml`, а в коді читати через `importlib.metadata` (як у моєму попередньому прикладі) — тоді «два місця» зникає. `license = "GPL-3.0"` за PEP 639 має бути `"GPL-3.0-only"`.
- `buildozer.spec`: `source.include_exts = py,png,jpg,mp3`. Тепер гра потребує ще **`json`** (мови), **`ttf`** (шрифти) та **`ico`**; без них упакований застосунок не знайде файлів. `version.filename` тепер правильно вказує на `__init__.py` ✅.
- Тут же: `buildozer` збирає Android-застосунки; чи працює там `pygame-ce` (а не `pygame_sdl2`) — я не перевіряв.

### 1.6 🟡 Існуючі збереження (`config.json`) читаються з іншим змістом
Раніше `level` означав «найвищий відкритий рівень» (1, 2, 3, 3.1), тепер — «останній пройдений» (0–3). Гравець зі старим `level: 2` (відкрито другий рівень, перший пройдено) тепер уважається таким, що пройшов другий, і йому відкриється третій. Для одного розробника не критично; для гравців додайте `"version": 2` у конфіг і міграцію `level = max(0, old - 1)` (для `3.1` → `3`).

### 1.7 🟡 Дрібниці після рефакторингу
- `bootstrap.py`: `def boot()` і в кінці `boot = boot()` — змінна перекриває функцію (повторно викликати не вийде; плутає лінтер). Назвіть функцію `create_context()`.
- `bootstrap.py`: порожні закоментовані `#class Display:` …, невикористаний `class App`, закоментований `os.environ[...]` — або реалізуйте, або приберіть.
- `FrameClock`: `self.limit` ніде не використовується, а `if tick < self.limit[0]: self.fps = tick` — те саме, що вже присвоєно на рядок вище (мертва гілка; до того ж `limit[0]` впаде, якщо драйвер поверне порожній список). Корисніше, щоб `tick()` повертав `dt`:
  ```python
  def tick(self) -> float:
      return self.clock.tick(self.fps) / 1000
  ```
- `button.py`: `from Aircraft.module.ui import …, text, …` — тепер `text` це *модуль*, а анотація `class_text: "text"` мала б бути класом `Text`. Працює лише тому, що `from pkg import submodule` підвантажує модуль. Імпортуйте `from Aircraft.module.ui.text import Text`.
- `config.py` (`PathUrlFix`): `main_root == reserve_root` порівнює `str` із `Path` — **завжди `False`** (перевірено), а `"AppData/Local/Temp" in reserve_root.name` ніколи не збігається (`name` — це лише ім'я теки). Фактично клас просто повертає `reserve_root`, і виходить правильно; решту можна видалити (`LIBRARY_ROOT = Path(__file__).parents[2]`). Для PyInstaller — `sys._MEIPASS`, як у старому прикладі.
- `russian.json`: `"Еффекты"` → **«Эффекты»**; «Включена/Выключена» узгоджено з «Музыка», але не з множиною «Эффекты/Анимации» (є «Включены/Выключены»), тож краще окремі фрази або нейтральне «Вкл./Выкл.».
- `assets/` у репозиторії лежить `data/config.json` та `Logs/` — вони в `.gitignore` (`*data`, `*Logs`), але шаблони надто широкі (див. §3, `.gitignore`).

---

## 2. 💬 Ваше заперечення щодо назв мов («English / Українська / Русский»)

Ви написали, що в майбутньому планується автовизначення мов: щоб додати мову, достатньо буде покласти файл. **Згоден — це правильніша ціль, ніж моя порада «зробити константи»**, і я знімаю пункт у тому вигляді, в якому він був. Моє зауваження стосувалось лише поточного механізму (назва мови «працює», бо `set_base_text` повертає ключ, якщо його немає в словнику), але при автовизначенні цей механізм однаково зникне.

Як це зручно зробити:
1. Назва мови живе **у самому файлі**, наприклад службовий ключ:
   ```json
   { "_meta": { "code": "UA", "name": "Українська" }, "start": "Розпочати", … }
   ```
   Тоді кнопка мови бере підпис із `_meta.name`, а не з коду.
2. Під час запуску скануйте `assets/language/*.json`, перевіряйте, що це `dict[str, str]` з `_meta.code`, і пропускайте/логуйте невалідні файли. Мови, чий файл пропав або пошкоджений, не повинні валити гру — це знову пункт §1.1 (запасна англійська).
3. Зверніть увагу: меню мов досі має **4 фіксовані кнопки** (`button_1..4`, створені в `bootstrap`). Для довільної кількості мов потрібен динамічний список — і тут прокрутка колесом у `language_menu.py` (`scroll_y`, `sf`, закоментовані `add_coord`) якраз стане в пригоді. У минулому ревʼю я назвав цей код «мертвим» — для готового вигляду це так, але як заготовка під ваш план він доречний, тож **цей пункт теж знімаю**; просто доведіть його до кінця або на час прибріть.
4. Коли в `config.json` зберігається код мови, а файлу немає, падайте назад на англійську й виправляйте значення в конфігу.

---

## 3. ❌ Що лишилось відкритим (по файлах)

Нижче — лише пункти, які **не** виправлені; детальні приклади — у попередньому `IMPROVE_CURRENT.md`.

**`main.py`** — прибрати чотири дубльовані `try/except … raise` з меню (їх тепер ловить `start()`); додати `log.delete_log()`/закриття логу на виході (або взагалі відмовитись від цього методу, див. `logger.py`).

**`core/bootstrap.py`** — 🟠 `boot` усе ще створюється при імпорті; `AppContext` ≈50 полів із типом `None` (`background: None`, `tick_fps: None`…); невикористані `bgX`, `bgX2`, `effect_game`, `ENGLISH/UKRAINIAN/RUSSIAN` (потрібні лише для `language_menu`); `ImageLoader(…).show()` для іконки може повернути `None`; `SysFont` для `VERS_GAME` (`Font((None, …))`) — усе ще системний шрифт; звук без `NullSound` (падіння на машині без аудіо); гучності `0.01`/`0.05`/`0.1` «магічні».

**`core/app_state.py`** — лише перейменовано (`*Cache` → `*State`); це ті самі глобальні прапорці, що не скидаються після винятку. Замінити поверненням результату зі сцени.

**`module/__init__.py`, `logger.py`, `loader.py`** — 🟠 циклічні імпорти все ще тримаються на порядку рядків (`logger.py: from Aircraft.module import url_fixer`; `loader.py: from Aircraft.module import url_fixer, log`). Імпортуйте з `…file_manager.config` напряму. `log.debug(LIBRARY_ROOT.debug())` усе ще виконується при імпорті пакета.

**`module/event.py`** — 🟠 `SceneManager` (три гілки `scenes[0]/[-1]/else`), `Mouse.event_button_check` (два взаємно скидувані булеві) без змін; дебаунс 200 мс усе ще з побічним ефектом у запиті; `Mouse.set_config` не використовується.

**`module/music.py`** — 🟠 `_paused` не синхронізований із `music_pause()` (її напряму викликає `game.py`); `music_unpause` насправді перезапускає трек; `music_load` не скидає `archive`; `Music.__init__` без обробки помилок; `create_channel` → `play`.

**`module/surface.py`** — 🔴 `py.WINDOWMAXIMIZED` (це тип події, а не прапорець вікна) передається як прапорець `set_mode`; 🔴 `for i in info: self.width = i.width` бере **останній** монітор; 🟠 розміри `float`; залежність `screeninfo` (є `py.display.get_desktop_sizes()`); `StandardSurface`/`SubSurface` не використовуються; `DOUBLEBUF | HWSURFACE` без ефекту. Радикальне спрощення: `set_mode((1920, 1080), py.SCALED | py.RESIZABLE)` без ручного letterbox.

**`module/file_manager/config.py`** — 🟠 `config.json` пишеться в `assets/data` (для зібраного застосунку потрібна користувацька тека, напр. `platformdirs.user_config_dir`); мертві умови `PathUrlFix`, див. §1.7.

**`module/file_manager/json_handler.py`** — 🟠 запис не атомарний (`os.replace`), пошкоджений файл **затирається** значеннями за замовчуванням замість `.bak`; немає валідації типів (`"level": "abc"` → `TypeError` у `level_menu`); `"True"/"False"` як рядки; `CheckedDict.check` бере лише першу пару й падає на `{}`; `reader()` логує `self.data` замість прочитаних даних; невірні анотації (`default: None`, `data.setter(new_data: str)`).

**`module/file_manager/loader.py`** — 🔴 `log.error(f"…", e, exc_info=True, …)` — зайвий позиційний `e` ламає форматування логера (`--- Logging error ---`); 🔴 при помилці `size`/`obj` не задані → `AttributeError`, а `show()` повертає `None` → `blit(None)` посеред гри; 🟠 немає `convert()/convert_alpha()`; `bonus.jpg` без прозорості. Новий `FontLoader` теж без обробки помилок (`FileNotFoundError` при відсутньому `.ttf` обірве запуск без діагностики).

**`module/file_manager/logger.py`** — 🟠 ≈100 рядків обгорток замість `logging.getLogger("aircraft")` + `RotatingFileHandler`; обгортки з `stacklevel=1` показують у логах `logger.py`; новий файл на кожен запуск у `assets/Logs` без обмеження; `basicConfig` на рівні імпорту; прапорець `danger`.

**`module/ui/text.py`** — 🟠 `DrawText.draw_text(self, …)` з «чужим» `self`; `Text.set_language(dict)` несумісний із `LanguageSetter`; `StandardText` + `TriggerText` → один `Translator`; `__initial_font__` — власний dunder. Новий `Font`, див. §1.2.

**`module/ui/render.py`** — 🔴 `Rectangle.draw_object`: `border_radius` ніколи не діє через `radius=50` для всіх кутів ✔︎ (перевірено); 🔴 параметр `font` у `DrawTextExp.draw_text` ігнорується (береться `self.text.font`), через що 🔴 **колір тексту кнопок завжди чорний** (`button.py::get_text` передає `color` на місце `font`); 🟠 `if/elif` для `rect` продубльовано в двох класах; `Line.draw_object` — у pygame-ce 5-й аргумент `aaline` це `width`, у класичному pygame — `blend`.

**`module/ui/button.py`** — 🔴 `AnimationMove.__init__`/`DrawTextExp.__init__` не викликаються з `ButtonCollector.__init__` (`move_status` існує лише після першого `moved()`); 🟠 `ButtonInfo` з атрибутами класу, подвійний `ButtonBase.__init__` у `CanvasButton`, `size: tuple = (float, float)` (кортеж *типів*); `callback` змішує перевірку, клік і малювання (двічі малює); `controller()` не працює; `bool_custom` без застосування.

**`module/ui/animation.py`** — 🔴 параметр `milliseconds` насправді секунди (`60 * 0.5` кадрів) і залежить від FPS; 🔴 `Resizable` нерабочий (`tuple * float`) і не використовується — видалити; 🟠 `set_func` блокується глобальним `task.status`.

**`menu/game.py`** — 🔴 таймери `set_timer(...)` не скасовуються після гри; 🔴 швидкість гравця усікається до цілого (`Rect.move(0, 3.456)` → 3, при ширині < ≈556 px = 0 ✔︎); 🔴 рух у «пікселях за кадр» (не `dt`), швидкості ворогів не масштабуються під роздільність; 🟠 ворог створюється з `randint(0, height)` (виходить за низ), бонус — `x` до `width`; `listdir` вантажить усі файли теки (`Thumbs.db`/`.DS_Store`) і сортує не «природно»; `pressed_keys` береться до `event_pool()`; списки `[img, rect, speed]`; глобальний стан замість `Player/Enemy/GameScene`; баланс (рівень 3 = 1500 бонусів при одному на 2,5 с ≈ 1 год); немає екранів «Рівень пройдено/Програш».

**`menu/level_menu.py`** — 🔴 `source(...)` запускається прямо в колбеку кнопки (вкладений цикл); 🔴 клік «Level 2/3» озвучується *до* перевірки доступності, закриті рівні виглядають як відкриті; 🟠 три однакові колбеки замість циклу по `LEVELS`; `_button_get/_button_hide/draw_menu_buttons` скопійовані в три меню.

**`menu/main_menu.py`** — 🟠 той самий копіпаст меню (`ButtonMenu`); колбеки змішують «що відкрити» й «як закрити» (`set_current_scene` + `set_func` + `_button_hide`); різна обробка `QUIT` між меню (`work = False` тут, `py.quit(); sys.exit()` деінде); закоментований код.

**`menu/language_menu.py`** — 🟠 три однакові колбеки мов → параметризований (особливо до планів на автовизначення, §2); кнопка «Назад» все ще підписана `"exit"` («Вихід») — додайте ключ `"back"`; невикористані імпорти/закоментований код.

**`menu/settings_menu.py`** — 🔴 (висновок із коду) тло не перемальовується щокадру → залишки заливки наведеної кнопки та «потовщення» тексту з антиаліасингом; `options()` повертає `bool`, а як `Task` результат ігнорується; три ручних перемикача → `toggle(key)`; `_fon`, `_surfM_`, `button_p`, `lines` створюються на імпорті; `CoordinateOptions` з геттерами/сеттерами → `NamedTuple`.

**`.gitignore`** — 🟠 `*data`, `*output`, `*Logs` надто широкі (ловлять будь-що, що закінчується на `data`, напр. майбутній `metadata/`) → `src/Aircraft/assets/data/`, `src/Aircraft/assets/Logs/`; додайте `.venv/`, `dist/`, `.buildozer/`, `*.log`. Є одразу `poetry.lock` та `uv.lock` — залиште один менеджер.

**`pyproject.toml`** — 🟠 див. §1.5; залежність `screeninfo` після переходу на `get_desktop_sizes()` не потрібна.

**Тести/інструменти** — ❌ немає `ruff`, `mypy`, `pytest`; після виправлень §1.1, `Task`, прогресу рівнів і паритету мовних файлів це найдешевші тести, які варто написати першими.

---

## 4. Рекомендований порядок
1. §1.1 (запасна мова), §1.4 (шрифт Georgia), `loader.py` (логер + `None`), `render.py`/`button.py` (колір, радіус) — маленькі й безпечні.
2. `game.py`: скасування таймерів, `dt` і позиція як `Vector2`, потім `surface.py` (`WINDOWMAXIMIZED`, монітор).
3. §1.2/§1.3: або прибрати `Font`-обгортку, або привести до ладу; дописати `layout.py`.
4. Автовизначення мов (§2) разом із динамічним меню мов і прокруткою.
5. Рефакторинг сцен (`SceneManager`/`*State`/`Task` → стек) та спільний `ButtonMenu` — найбільший обсяг, робіть після п. 1–4.
6. Пакування: `pyproject` (build-system + версія), `buildozer.spec` (`json,ttf,ico`), `.gitignore`.
