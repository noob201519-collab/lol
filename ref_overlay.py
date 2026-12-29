"""그림 참고용 반투명 오버레이 (Windows 전용)"""
import ctypes
import os
import time
import tkinter as tk
from tkinter import filedialog, messagebox

import cv2
from PIL import Image, ImageOps, ImageTk

try:
    ctypes.windll.shcore.SetProcessDpiAwareness(1)  # 고배율 화면에서 흐림 방지
except Exception:
    pass

user32 = ctypes.windll.user32
KEY = "#010203"  # 이 색은 완전히 투명하게 처리됨
KEY_RGB = (1, 2, 3)
VIDEO_EXT = {".mp4", ".mov", ".avi", ".mkv", ".webm", ".wmv"}
GWL_EXSTYLE, WS_EX_TRANSPARENT, WS_EX_LAYERED = -20, 0x20, 0x80000


class App:
    def __init__(self, root):
        self.root = root
        self.src = None          # 원본 PIL 이미지
        self.cap = None          # 영상
        self.fps, self.total, self.pos, self.acc = 30.0, 0, 0, 0.0
        self.playing = False
        self.last = time.time()
        self.down = set()

        self.through = tk.BooleanVar(value=False)
        self.pin = tk.BooleanVar(value=True)
        self.flip = tk.BooleanVar(value=False)
        self.gray = tk.BooleanVar(value=False)
        self.opacity = tk.IntVar(value=60)
        self.size = tk.IntVar(value=100)
        self.speed = tk.DoubleVar(value=1.0)

        self.build_overlay()
        self.build_controls()
        self.apply_window()
        self.tick()

    # ---------- 화면 구성 ----------
    def build_overlay(self):
        self.ov = tk.Toplevel(self.root)
        self.ov.overrideredirect(True)
        self.ov.configure(bg=KEY)
        self.ov.attributes("-transparentcolor", KEY)
        self.ov.geometry("+200+200")
        self.canvas = tk.Canvas(self.ov, bg=KEY, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<ButtonPress-1>", self.drag_start)
        self.canvas.bind("<B1-Motion>", self.drag)
        self.canvas.bind("<MouseWheel>", self.wheel)
        self.ov.withdraw()

    def build_controls(self):
        r = self.root
        r.title("참고 오버레이")
        r.resizable(False, False)
        r.attributes("-topmost", True)
        f = tk.Frame(r, padx=10, pady=8)
        f.pack()
        tk.Button(f, text="이미지/영상 열기", command=self.open_file).pack(fill="x")

        checks = tk.Frame(f)
        checks.pack(pady=4)
        for text, var, cmd in (("PIN", self.pin, self.apply_window),
                               ("통과", self.through, self.apply_window),
                               ("좌우반전", self.flip, self.render),
                               ("흑백", self.gray, self.render)):
            tk.Checkbutton(checks, text=text, variable=var, command=cmd).pack(side="left")

        def slider(text, var, lo, hi, step, cmd=None):
            tk.Scale(f, label=text, variable=var, from_=lo, to=hi, resolution=step,
                     orient="horizontal", length=260, command=cmd).pack()

        slider("투명도(%)", self.opacity, 5, 100, 1, lambda _: self.apply_window())
        slider("크기(%)", self.size, 5, 400, 1, lambda _: self.render())
        slider("재생 속도(배)", self.speed, 0.01, 4.0, 0.01)

        bar = tk.Frame(f)
        bar.pack(pady=4)
        tk.Button(bar, text="◀ 프레임", command=lambda: self.step(-1)).pack(side="left")
        tk.Button(bar, text="재생/정지", command=self.toggle_play).pack(side="left", padx=4)
        tk.Button(bar, text="프레임 ▶", command=lambda: self.step(1)).pack(side="left")
        self.info = tk.Label(f, text="파일을 열어 주세요")
        self.info.pack()
        tk.Label(f, justify="left", fg="gray", text=(
            "Ctrl+Alt+T 통과   Ctrl+Alt+H 숨기기\n"
            "Ctrl+Alt+Space 재생/정지\n"
            "Ctrl+Alt+, / . 프레임 이동\n"
            "Ctrl+Alt+PageUp / PageDown 투명도")).pack()

    # ---------- 창 속성 ----------
    def apply_window(self):
        self.ov.attributes("-alpha", self.opacity.get() / 100)
        self.ov.attributes("-topmost", self.pin.get())
        self.ov.update_idletasks()
        hwnd = user32.GetAncestor(self.ov.winfo_id(), 2)  # 최상위 창 핸들
        style = user32.GetWindowLongW(hwnd, GWL_EXSTYLE) | WS_EX_LAYERED
        if self.through.get():
            style |= WS_EX_TRANSPARENT
        else:
            style &= ~WS_EX_TRANSPARENT
        user32.SetWindowLongW(hwnd, GWL_EXSTYLE, style)
        self.draw_grip()
        self.root.lift()

    # ---------- 파일 ----------
    def open_file(self):
        path = filedialog.askopenfilename(filetypes=[
            ("이미지/영상", "*.png *.jpg *.jpeg *.webp *.bmp *.mp4 *.mov *.avi *.mkv *.webm *.wmv"),
            ("모든 파일", "*.*")])
        if not path:
            return
        try:
            if os.path.splitext(path)[1].lower() in VIDEO_EXT:
                cap = cv2.VideoCapture(path)
                ok, frame = cap.read()
                if not ok:
                    raise ValueError("영상을 읽을 수 없습니다.")
                self.release()
                self.cap = cap
                self.fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
                self.total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
                self.pos, self.acc, self.playing = 0, 0.0, True
                self.src = self.to_pil(frame)
            else:
                img = ImageOps.exif_transpose(Image.open(path)).convert("RGBA")
                self.release()
                self.src, self.playing = img, False
        except Exception as e:
            messagebox.showerror("열기 실패", str(e))
            return
        # 화면보다 큰 파일은 화면의 60% 높이에 맞춤
        fit = min(1.0, self.root.winfo_screenheight() * 0.6 / self.src.height,
                  self.root.winfo_screenwidth() * 0.6 / self.src.width)
        self.size.set(max(5, int(fit * 100)))
        self.ov.deiconify()
        self.render()
        self.apply_window()
        self.update_info()

    def release(self):
        if self.cap:
            self.cap.release()
        self.cap = None

    @staticmethod
    def to_pil(frame):
        return Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)).convert("RGBA")

    # ---------- 그리기 ----------
    def render(self):
        if self.src is None:
            return
        scale = self.size.get() / 100
        w, h = max(1, int(self.src.width * scale)), max(1, int(self.src.height * scale))
        img = self.src.resize((w, h), Image.BILINEAR if self.cap else Image.LANCZOS)
        if self.flip.get():
            img = ImageOps.mirror(img)
        alpha = img.getchannel("A").point(lambda a: 255 if a > 127 else 0)
        rgb = img.convert("RGB")
        if self.gray.get():
            rgb = ImageOps.grayscale(rgb).convert("RGB")
        out = Image.new("RGB", (w, h), KEY_RGB)
        out.paste(rgb, (0, 0), alpha)
        self.photo = ImageTk.PhotoImage(out)
        self.ov.geometry(f"{w}x{h}")
        self.canvas.delete("all")
        self.canvas.create_image(0, 0, image=self.photo, anchor="nw")
        self.draw_grip()

    def draw_grip(self):
        """통과가 꺼져 있을 때만 오른쪽 아래에 크기 조절 손잡이 표시"""
        self.canvas.delete("grip")
        if self.src is None or self.through.get():
            return
        scale = self.size.get() / 100
        w, h = int(self.src.width * scale), int(self.src.height * scale)
        self.canvas.create_rectangle(w - 18, h - 18, w, h, fill="#2f80ed",
                                     outline="white", tags="grip")

    # ---------- 마우스 ----------
    def drag_start(self, e):
        self.start = (e.x_root, e.y_root, self.ov.winfo_x(), self.ov.winfo_y(), self.size.get())
        self.resizing = e.x > self.canvas.winfo_width() - 18 and e.y > self.canvas.winfo_height() - 18

    def drag(self, e):
        x, y, wx, wy, size = self.start
        if self.resizing:
            new = size + (e.x_root - x) * 100 / self.src.width
            self.size.set(int(min(400, max(5, new))))
            self.render()
        else:
            self.ov.geometry(f"+{wx + e.x_root - x}+{wy + e.y_root - y}")

    def wheel(self, e):
        self.size.set(min(400, max(5, self.size.get() + (5 if e.delta > 0 else -5))))
        self.render()

    # ---------- 영상 ----------
    def show_frame(self, index):
        if self.total > 0:
            index %= self.total
        if index != self.pos + 1:
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, index)
        ok, frame = self.cap.read()
        if not ok:  # 끝이면 처음으로
            index = 0
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            ok, frame = self.cap.read()
        if ok:
            self.pos = index
            self.src = self.to_pil(frame)
            self.render()
            self.update_info()

    def step(self, n):
        if self.cap:
            self.playing = False
            self.show_frame(self.pos + n)

    def toggle_play(self):
        if self.cap:
            self.playing = not self.playing

    def update_info(self):
        text = f"프레임 {self.pos + 1} / {self.total}" if self.cap else "이미지"
        self.info.config(text=text)

    # ---------- 단축키 / 반복 ----------
    def hotkeys(self):
        def pressed(vk):
            return user32.GetAsyncKeyState(vk) & 0x8000

        actions = {
            0x54: lambda: (self.through.set(not self.through.get()), self.apply_window()),
            0x48: self.toggle_hide,
            0x20: self.toggle_play,
            0xBC: lambda: self.step(-1),
            0xBE: lambda: self.step(1),
            0x21: lambda: (self.opacity.set(min(100, self.opacity.get() + 5)), self.apply_window()),
            0x22: lambda: (self.opacity.set(max(5, self.opacity.get() - 5)), self.apply_window()),
        }
        mods = pressed(0x11) and pressed(0x12)  # Ctrl + Alt
        for vk, action in actions.items():
            if mods and pressed(vk):
                if vk not in self.down:
                    self.down.add(vk)
                    action()
            else:
                self.down.discard(vk)

    def toggle_hide(self):
        if self.src is None:
            return
        if self.ov.state() == "withdrawn":
            self.ov.deiconify()
            self.apply_window()
        else:
            self.ov.withdraw()

    def tick(self):
        now = time.time()
        dt, self.last = now - self.last, now
        self.hotkeys()
        if self.cap and self.playing:
            self.acc += min(dt, 0.25) * self.fps * self.speed.get()
            n = int(self.acc)
            if n:
                self.acc -= n
                self.show_frame(self.pos + n)
        self.root.after(15, self.tick)


if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()
