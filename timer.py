# region ИМПОРТЫ
import os
import sys
import time
import threading
import winsound
import configparser
import pystray
from PIL import Image, ImageDraw
import logging
# endregion

# region КОНСТАНТЫ
if getattr(sys, 'frozen', False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

ICON_FILE = os.path.join(BASE_DIR, "icon.ico")
CONFIG_FILE = os.path.join(BASE_DIR, "simpleTimer.ini")
LOG_FILE = os.path.join(BASE_DIR, "simpleTimer.log")
SOUND_A = os.path.join(BASE_DIR, "beep_a.wav")
SOUND_B = os.path.join(BASE_DIR, "beep_b.wav")
# endregion

# region ЛОГИРОВАНИЕ
class ColoredConsoleFormatter(logging.Formatter):
    # ANSI
    GREY = "\033[38;20m"
    GREEN = "\033[32;20m"
    YELLOW = "\033[33;20m"
    RED = "\033[31;20m"
    BOLD_RED = "\033[31;1m"
    RESET = "\033[0m"

    # шаблон простого формата
    LOG_FORMAT = "%(asctime)s [%(levelname)s] [%(name)s] %(message)s"

    # сборка готовых форматов для цветных строк
    FORMATS = {
        logging.DEBUG: GREY + LOG_FORMAT + RESET,
        logging.INFO: GREEN + LOG_FORMAT + RESET,
        logging.WARNING: YELLOW + LOG_FORMAT + RESET,
        logging.ERROR: RED + LOG_FORMAT + RESET,
        logging.CRITICAL: BOLD_RED + LOG_FORMAT + RESET
    }

    def format(self, record):
        """переопределение из logging"""
        logFormat = self.FORMATS.get(record.levelno)
        formatter = logging.Formatter(logFormat, datefmt="%Y-%m-%d %H:%M:%S")
        return formatter.format(record)

# для консоли
consoleHandler = logging.StreamHandler(sys.stdout)
consoleHandler.setFormatter(ColoredConsoleFormatter())

# для файла с чистым форматом
fileFormatter = logging.Formatter(
    fmt="%(asctime)s [%(levelname)s] [%(name)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
fileHandler = logging.FileHandler(LOG_FILE, mode="a", encoding="utf-8")
fileHandler.setFormatter(fileFormatter)

# переназначение главного логгера и очищение/назначение хендлеров
logger = logging.getLogger()
logger.setLevel(logging.DEBUG)
logger.handlers.clear()  # очистка старых хендлеров
logger.addHandler(consoleHandler)
logger.addHandler(fileHandler)
# endregion

# region КОНФИГ
def loadOrCreateConfig():
    cfg = configparser.ConfigParser()
    if not os.path.exists(CONFIG_FILE):
        cfg["Timer"] = {
            "interval_a_seconds": "60",  # 20 минут
            "interval_b_seconds": "60",  # 50 минут
            "start_with": "a",
        }
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            cfg.write(f)
    else:
        cfg.read(CONFIG_FILE, encoding="utf-8")

    a = cfg.getint("Timer", "interval_a_seconds", fallback=60)
    b = cfg.getint("Timer", "interval_b_seconds", fallback=30)
    start = cfg.get("Timer", "start_with", fallback="a").strip().lower()
    return max(1, a), max(1, b), start



INTERVAL_A, INTERVAL_B, START_WITH = loadOrCreateConfig()
logger.info(f"CONFIG: A={INTERVAL_A}s B={INTERVAL_B}s start={START_WITH}")
# endregion

# region ТАЙМЕР И ЗВУК
running = True
currentMode = START_WITH if START_WITH in ("a", "b") else "a"
lastSignal = time.time()
soundLock = threading.Lock()
statusLock = threading.Lock()
statusText = "init"

def beep():
    """если файла нет играется звук"""
    try:
        # частота 200 или 300. 250 мс
        winsound.Beep(200 if currentMode == "a" else 300, 250)
        logger.info(f"BEEP mode={currentMode} done")
    except Exception as e:
        logger.info(f"BEEP mode={currentMode} error: {e!r}")

def playFile(path):
    """проигрывание файла звука"""
    logger.info(f"playing file start: {path} exists={os.path.exists(path)}")
    with soundLock:
        try:
            winsound.PlaySound(path, winsound.SND_FILENAME)
            logger.info("playing file done")
        except Exception as e:
            logger.error(f"playing file error: {e!r}")
            beep()

def playSound(mode: str):
    """проигрывание звука"""
    path = SOUND_A if mode == "a" else SOUND_B
    exists = os.path.exists(path)
    logger.info(f"playSound mode={mode} path={path} exists={exists}")
    if exists:
        # звук проигрывается, таймер не зависает
        threading.Thread(target=playFile, args=(path,), daemon=True).start()
        return

    threading.Thread(target=beep, daemon=True).start()

def timerLoop():
    """цикл таймера"""
    global currentMode, lastSignal, running, statusText
    logger.info("timerLoop started")
    while running:
        interval = INTERVAL_A if currentMode == "a" else INTERVAL_B
        target = lastSignal + interval
        while running and time.time() < target:
            remaining = int(target - time.time())
            with statusLock:
                statusText = f"mode={currentMode} interval={interval}s remaining={max(0, remaining)}s"
            time.sleep(1)
        if not running:
            logger.warning("timerLoop stopped")
            break
        logger.info(f"signal mode={currentMode}")
        playSound(currentMode)
        currentMode = "b" if currentMode == "a" else "a"
        lastSignal = time.time()
        logger.info(f"NEXT mode={currentMode}")
# endregion

# region ТРЕЙ
def loadIcon(color=(200, 160, 60)):
    if os.path.exists(ICON_FILE):
        img = Image.open(ICON_FILE).convert("RGBA")
        r, g, b, a = img.split()
        new_r = Image.new("L", img.size, color[0])
        new_g = Image.new("L", img.size, color[1])
        new_b = Image.new("L", img.size, color[2])
        return Image.merge("RGBA", (new_r, new_g, new_b, a))
    # fallback, если файла нет
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse((8, 8, 56, 56), fill=(20, 20, 20, 255), outline=color + (255,), width=4)
    return img

def onQuit(icon, item):
    global running
    logger.info("QUIT requested")
    running = False
    icon.stop()

def onReset(icon, item):
    global currentMode, lastSignal
    logger.info("RESET requested")
    currentMode = "a"
    lastSignal = time.time()

def onTest_a(icon, item):
    logger.info("TEST A requested")
    playSound("a")

def onTest_b(icon, item):
    logger.info("TEST B requested")
    playSound("b")

def onStatus(icon, item):
    with statusLock:
        s = statusText
    logger.info(f"STATUS: {s}")
    try:
        # показать в трее (Windows notification)
        icon.notify(s, "simpleTimer")
    except Exception:
        pass
# endregion

# region ТОЧКА ВХОДА
def main():
    # создается таймер, трей не ждет и создается
    logger.info("main() start")
    t = threading.Thread(target=timerLoop, daemon=True)
    t.start()

    menu = pystray.Menu(
        pystray.MenuItem("Status", onStatus),
        pystray.MenuItem("Test A", onTest_a),
        pystray.MenuItem("Test B", onTest_b),
        pystray.MenuItem("Reset loop", onReset),
        pystray.MenuItem("Quit", onQuit),
    )
    icon = pystray.Icon("simpleTimer", loadIcon(), "simpleTimer", menu)
    logger.info("icon.run() start")
    icon.run()
    logger.info("icon.run() finished")

if __name__ == "__main__":
    main()
# endregion