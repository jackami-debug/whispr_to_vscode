import time
import pyperclip
from pystray import Icon, Menu, MenuItem
from PIL import Image, ImageDraw
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import threading
import sys

FILE_PATH = "text.txt"
latest_text = ""

# 建立托盤圖示
def create_icon(color):
    image = Image.new("RGB", (64, 64), "black")
    dc = ImageDraw.Draw(image)
    dc.rectangle([16, 16, 48, 48], fill=color)
    return image

def on_quit(icon, item):
    icon.stop()
    observer.stop()
    sys.exit(0)

# 檔案監聽器
class FileChangeHandler(FileSystemEventHandler):
    def on_modified(self, event):
        global latest_text
        if event.src_path.endswith(FILE_PATH):
            try:
                with open(FILE_PATH, "r", encoding="utf-8") as f:
                    text = f.read().strip()
                if text and text != latest_text:
                    latest_text = text
                    pyperclip.copy(text)
                    print(f"📋 已複製到剪貼簿: {text}")
                    tray_icon.icon = create_icon("green")
                    tray_icon.title = "✅ 已更新"
            except Exception as e:
                print("⚠️ 讀取失敗:", e)

def run_tray():
    global tray_icon
    menu = Menu(MenuItem("退出", on_quit))
    tray_icon = Icon("WisprClipboard", create_icon("white"), menu=menu)
    tray_icon.run()

if __name__ == "__main__":
    # 啟動檔案監聽
    event_handler = FileChangeHandler()
    observer = Observer()
    observer.schedule(event_handler, ".", recursive=False)
    observer.start()

    # 啟動托盤
    threading.Thread(target=run_tray, daemon=True).start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()
