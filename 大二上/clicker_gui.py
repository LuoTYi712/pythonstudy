import tkinter as tk
from tkinter import messagebox
import pyautogui
import threading
import time


class ClickerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("连点器")

        self.interval_label = tk.Label(root, text="点击间隔（秒）:")
        self.interval_label.pack()
        self.interval_entry = tk.Entry(root)
        self.interval_entry.pack()

        self.duration_label = tk.Label(root, text="持续时间（秒）:")
        self.duration_label.pack()
        self.duration_entry = tk.Entry(root)
        self.duration_entry.pack()

        self.select_area_button = tk.Button(root, text="选择区域", command=self.select_area)
        self.select_area_button.pack()

        self.start_button = tk.Button(root, text="开始", command=self.start_clicking)
        self.start_button.pack()

        self.stop_button = tk.Button(root, text="停止", command=self.stop_clicking)
        self.stop_button.pack()

        self.clicking = False
        self.click_thread = None
        self.area_region = None

    def select_area(self):
        messagebox.showinfo("提示", "请使用鼠标拖动选择要点击的区域")
        self.root.withdraw()  # 隐藏主窗口
        time.sleep(0.5)  # 给用户时间切换到桌面

        # 获取用户拖动选择的区域
        x1, y1 = pyautogui.position()
        messagebox.showinfo("提示", "请移动到选择区域的对角，然后按 Enter 键确认")
        x2, y2 = pyautogui.position()

        self.area_region = (min(x1, x2), min(y1, y2), abs(x2 - x1), abs(y2 - y1))

        self.root.deiconify()  # 恢复主窗口
        messagebox.showinfo("提示", f"区域已选择: {self.area_region}")

    def start_clicking(self):
        try:
            self.interval = float(self.interval_entry.get())
            self.duration = int(self.duration_entry.get())
        except ValueError:
            messagebox.showerror("错误", "请确保输入有效的数字")
            return

        if not self.area_region:
            messagebox.showerror("错误", "请先选择区域")
            return

        self.clicking = True
        self.click_thread = threading.Thread(target=self.click)
        self.click_thread.start()

    def stop_clicking(self):
        self.clicking = False
        if self.click_thread:
            self.click_thread.join()

    def click(self):
        end_time = time.time() + self.duration
        while time.time() < end_time and self.clicking:
            x, y, width, height = self.area_region
            pyautogui.click(x + width // 2, y + height // 2)
            time.sleep(self.interval)


if __name__ == "__main__":
    root = tk.Tk()
    app = ClickerApp(root)
    root.mainloop()
