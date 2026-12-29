**Що виправити першим (топ-7):**
1. 🔴 `game.py` — перемога не завершує гру (`_game_work = False` — мертва змінна).
2. 🔴 `game.py` — проходження рівня 1 після рівня 3 *знижує* прогрес у конфігу.
3. 🔴 `config.py` — шляхи працюють тільки на Windows (на Linux/macOS жоден ассет не знаходиться) ✔︎.
4. 🔴 `event.py` — `Task.get_tasks()` пропускає кожну другу задачу ✔︎.
6. 🔴 `bootstrap.py` — `set_fps()` без аргументів падає з `NameError` ✔︎.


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

🟡 `Mouse.set_config` — не використовується. `comparison_type`/`comparison_key` — назви кращі як `has_event`/`key_pressed`.

## core/metadata.py( Видалено, основу коду перенесено в Aicraft//__init__)

🟡 Версія в коді (`0.3.0`) і в майбутньому `pyproject.toml` розійдуться. Беріть версію з метаданих пакета:

```python
from importlib.metadata import version, PackageNotFoundError
try: __version__ = version("aircraft")
except PackageNotFoundError: __version__ = "0.0.0+dev"
```
Дві функції `get_version/get_author`, що просто повертають константи, — зайва обгортка.

---

## module/language.py

🟠 **Дубль `English = {...}` у коді + `english.json`.** Словник у коді старіший (немає ключа `"13"`), і він є запасним значенням `LanguageSetter._basic`. Тримайте одне джерело правди (JSON) і запасний варіант завантажуйте з нього ж.

🟠 **Числові ключі `"0"`, `"12"`, `"6"` — нечитабельно і крихко.** `boot.standard_text.set_base_text("12")` ніхто не розшифрує без відкритого JSON, а «6» використовується і для «Exit», і для «Назад» (у `language_menu`/`level_menu` кнопка «Назад» показує «Exit»). Використовуйте змістовні ключі: `"menu.start"`, `"menu.exit"`, `"settings.effect"`.

🟠 **Тихий fallback на порожній словник:** якщо файлу мови немає, `data = {}`, і UI показує сирі ключі (`"0"`, `"1"`). Краще відкотитися до англійської.

🟡 Рядок `f"%s language | %s file to way %s not found."` — f-префікс не потрібен, у тексті помилка («to way»). `LanguageSetter.checking_typical_language` — незрозуміла назва, і метод одночасно «шукає» й «присвоює».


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
