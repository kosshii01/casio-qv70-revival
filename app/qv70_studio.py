# -*- coding: utf-8 -*-
"""QV70 Studio — read-only Windows serial photo importer, v0.2.0.
Protocol reference: Ken-ichi Hayashi, QV-10 Serial Communications Protocol (1998).
https://www.asahi-net.or.jp/~xg2k-hys/qvprotocol-e.html
JPEG framing/table constants adapted from QVplay 0.95 via libgphoto2.
QVplay: Ken-ichi HAYASHI and Jun-ichiro "itojun" Itoh.
Original converter/table author: Jun-ichiro Itoh (freely redistributable).
Use at your own risk; BSD-style permission in upstream cam2jpgtab.h.
https://github.com/gphoto/libgphoto2/blob/master/camlibs/casio/cam2jpgtab.h
The default rendering reproduces the independently tested Pillow pipeline.
"""
import base64
import io
import json
import os
import queue
import re
import struct
import threading
import time
from datetime import datetime
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk

VERSION = "0.2.0"
BAUD_CODES = {9600: 46, 19200: 22, 38400: 11, 57600: 7, 115200: 3}
DEFAULT_BAUD = 115200
# Standard JFIF, baseline Huffman tables, 480x240 SOF with 3:2 luma sampling,
# and first scan marker. Quantization tables and all scans come from the camera.
HEAD = bytes.fromhex("ffd8ffe000104a46494600010101012c012c0000ffdb004300")
DQT2 = bytes.fromhex("ffdb004301")
FRAME = base64.b64decode(
    "/8AAEQgA8AHgAwEyAAIRAQMRAf/EAB8AAAEFAQEBAQEBAAAAAAAAAAABAgMEBQYHCAkKC//EALUQAAIBAwMCBAMFBQQEAAABfQECAwAEEQUSITFBBhNRYQcicRQygZGhCCNCscEVUtHwJDNicoIJChYXGBkaJSYnKCkqNDU2Nzg5OkNERUZHSElKU1RVVldYWVpjZGVmZ2hpanN0dXZ3eHl6g4SFhoeIiYqSk5SVlpeYmZqio6Slpqeoqaqys7S1tre4ubrCw8TFxsfIycrS09TV1tfY2drh4uPk5ebn6Onq8fLz9PX29/j5+v/EAB8BAAMBAQEBAQEBAQEAAAAAAAABAgMEBQYHCAkKC//EALURAAIBAgQEAwQHBQQEAAECdwABAgMRBAUhMQYSQVEHYXETIjKBCBRCkaGxwQkjM1LwFWJy0QoWJDThJfEXGBkaJicoKSo1Njc4OTpDREVGR0hJSlNUVVZXWFlaY2RlZmdoaWpzdHV2d3h5eoKDhIWGh4iJipKTlJWWl5iZmqKjpKWmp6ipqrKztLW2t7i5usLDxMXGx8jJytLT1NXW19jZ2uLj5OXm5+jp6vLz9PX29/j5+v/aAAgBAQAAPwA="
)
SCAN2 = bytes.fromhex("ffda0008010211003f00")
SCAN3 = bytes.fromhex("ffda0008010311003f00")
MAX_IMAGE = 1024 * 1024


class ProtocolError(Exception):
    pass


def reconstruct(raw):
    if len(raw) < 136:
        raise ValueError("画像データが短すぎます")
    y, cb, cr = struct.unpack(">HHH", raw[2:8])
    if not all((y, cb, cr)) or 136 + y + cb + cr != len(raw):
        raise ValueError("画像ヘッダーとデータ長が一致しません")
    return (HEAD + raw[8:72] + DQT2 + raw[72:136] + FRAME
            + raw[136:136+y] + SCAN2 + raw[136+y:136+y+cb]
            + SCAN3 + raw[136+y+cb:] + b"\xff\xd9")


def render(raw):
    with Image.open(io.BytesIO(reconstruct(raw))) as image:
        if image.size != (480, 240):
            raise ValueError("想定外の画像サイズ")
        return image.convert("RGB").resize((320, 240), Image.Resampling.LANCZOS)


def read_local(path):
    raw = Path(path).read_bytes()
    if Path(path).suffix.lower() == ".cam":
        # This offset is verified only for the supplied QV-LINK 2.6E/QV-70 CAMs.
        if raw[:2] != b"\x07\x20":
            raise ValueError("未対応のCAMヘッダーです")
        raw = raw[5703:]
    reconstruct(raw)
    return raw


class QV:
    """Read-only image commands plus temporary baud-rate negotiation (CB)."""
    def __init__(self, port=None, serial_obj=None):
        if serial_obj is None:
            import serial
            serial_obj = serial.Serial(port=None, baudrate=9600, bytesize=8,
                parity="N", stopbits=1, timeout=3, write_timeout=3,
                xonxoff=False, rtscts=False, dsrdtr=False)
            serial_obj.port = port
            serial_obj.dtr = True
            serial_obj.rts = False
            serial_obj.open()
            try:
                time.sleep(.5)
                serial_obj.reset_input_buffer()
            except Exception:
                serial_obj.close()
                raise
        self.s = serial_obj
        self.speed = 9600

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.s.close()

    def get(self, n):
        b = self.s.read(n)
        if len(b) != n:
            raise ProtocolError(f"受信タイムアウト ({len(b)}/{n} bytes)")
        return b

    def put(self, b):
        if self.s.write(b) != len(b):
            raise ProtocolError("送信が完了しませんでした")

    def command(self, code, param=b"", extra=0):
        if code not in (b"MP", b"DA", b"DL", b"MG", b"CB"):
            raise ValueError("読み出し専用コマンド以外は使用できません")
        if code == b"CB" and (len(param) != 1 or param[0] not in BAUD_CODES.values()):
            raise ValueError("未対応の通信速度です")
        data = code + param
        self.put(b"\x05" + data + b"\x06")
        actual = self.get(2)
        expected = bytes((6, (~sum(data)) & 255))
        if actual != expected:
            raise ProtocolError(f"{code.decode()} 応答異常: {actual.hex(' ')} / expected {expected.hex(' ')}")
        return self.get(extra) if extra else b""

    def count(self):
        return self.command(b"MP", extra=1)[0]

    def change_speed(self, baud):
        if baud not in BAUD_CODES:
            raise ValueError("未対応の通信速度です")
        if baud == self.speed:
            return
        # Camera acknowledges CB at the old speed; then switch host speed.
        self.command(b"CB", bytes((BAUD_CODES[baud],)))
        self.s.baudrate = baud
        self.speed = baud
        time.sleep(.1)

    def picture(self, index, progress=lambda n: None):
        if not 1 <= index <= 255:
            raise ValueError("画像番号が範囲外です")
        self.command(b"DA", bytes((index,)))
        self.command(b"DL")
        self.command(b"MG")
        self.put(b"\x12")
        result = bytearray()
        for _ in range(20000):
            header = self.get(3)
            if header[0] != 0x02:
                raise ProtocolError("画像ブロックの開始マーカーが不正です")
            size_bytes = header[1:]
            size = int.from_bytes(size_bytes, "big")
            if size > 4096 or len(result) + size > MAX_IMAGE:
                raise ProtocolError("画像ブロックが大きすぎます")
            payload = self.get(size + 2)
            block = payload[:-2]
            end, check = payload[-2:]
            if end not in (0x17, 0x03) or check != (~(sum(size_bytes) + sum(block) + end)) & 255:
                raise ProtocolError("画像ブロックのチェックサムまたは終端が不正です")
            if size == 0 and end != 0x03:
                raise ProtocolError("空の画像ブロックが不正です")
            result.extend(block)
            self.put(b"\x06")
            progress(len(result))
            if size == 0 and end == 0x03:
                return bytes(result)
            # The documented transfer terminates with a separate empty ETX frame.
        raise ProtocolError("画像ブロック数の上限に達しました")


CONFIG = Path(os.getenv("LOCALAPPDATA", str(Path.home()))) / "QV70Studio" / "settings.json"


def load_config():
    try:
        v = json.loads(CONFIG.read_text(encoding="utf-8"))
        return v if isinstance(v, dict) else {}
    except (OSError, ValueError):
        return {}


def save_config(data):
    try:
        CONFIG.parent.mkdir(parents=True, exist_ok=True)
        CONFIG.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    except OSError:
        pass


def save_picture(folder, stem, raw):
    # Encode completely before creating the final PNG; no BIN/JPEG sidecars.
    image = render(raw)
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    png = Path(folder) / (stem + ".png")
    with png.open("xb") as f:
        try:
            f.write(buffer.getvalue())
            f.flush()
        except OSError:
            f.close()
            png.unlink(missing_ok=True)
            raise
    return image, png


def make_batch(root):
    root = Path(root).expanduser()
    root.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    for i in range(1000):
        p = root / ("QV70_" + stamp + (f"_{i}" if i else ""))
        try:
            p.mkdir()
            return p
        except FileExistsError:
            continue
    raise OSError("保存先フォルダーを作成できません")


class Studio:
    def __init__(self, root):
        self.root = root
        root.title(f"QV70 Studio  {VERSION}")
        root.geometry("1050x680")
        root.minsize(780, 550)
        self.cfg = load_config()
        geometry = self.cfg.get("geometry", "")
        if not isinstance(geometry, str) or not re.fullmatch(r"\d+x\d+(?:[+-]\d+[+-]\d+)?", geometry):
            geometry = "1050x680"
        root.geometry(geometry)
        self.normal_geometry = geometry
        self.events = queue.Queue()
        self.stop = threading.Event()
        self.busy = False
        self.camera_port = None
        self.n = 0
        self.pictures = {}
        self.photo = None
        self.last_folder = None
        self.port = tk.StringVar(value=self.cfg.get("port", "COM5"))
        self.destination = tk.StringVar(value=self.cfg.get("destination", str(Path.home() / "Pictures" / "QV70")))
        baud = self.cfg.get("baud", DEFAULT_BAUD)
        self.baud = tk.StringVar(value=str(baud if baud in BAUD_CODES else DEFAULT_BAUD))
        self.checked = set()
        self.all_checked = tk.BooleanVar(value=False)
        self.checked_status = tk.StringVar(value="0枚選択")
        self.status = tk.StringVar(value="カメラをPLAYモードにして接続してください。")
        self.connection = tk.StringVar(value="未接続")
        self.details = tk.StringVar(value="画像を選択するとプレビューを表示します。")
        self.setup_style()
        self.build()
        self.refresh_ports()
        self.root.after(80, self.poll)
        root.protocol("WM_DELETE_WINDOW", self.close)
        root.bind("<Configure>", self.track_geometry, add="+")
        if self.cfg.get("window_state") == "zoomed":
            root.after_idle(lambda: root.state("zoomed"))

    def setup_style(self):
        s = ttk.Style(self.root)
        s.theme_use("clam")
        self.root.configure(bg="#f1f3f4")
        s.configure(".", font=("Segoe UI", 10), background="#f1f3f4", foreground="#1e292c")
        s.configure("TButton", padding=(12, 7))
        s.configure("Accent.TButton", background="#235b58", foreground="white", borderwidth=0)
        s.map("Accent.TButton", background=[("disabled", "#aebbbb"), ("active", "#32716d")])
        s.configure("Header.TLabel", font=("Segoe UI", 21, "bold"))
        s.configure("Muted.TLabel", foreground="#56666b")
        s.configure("Treeview", rowheight=28, fieldbackground="#ffffff", background="#ffffff")
        s.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))

    def build(self):
        outer = ttk.Frame(self.root, padding=20)
        outer.pack(fill="both", expand=True)
        title = ttk.Frame(outer)
        title.pack(fill="x", pady=(0, 14))
        ttk.Label(title, text="QV70 Studio", style="Header.TLabel").pack(side="left")
        ttk.Label(title, textvariable=self.connection, style="Muted.TLabel").pack(side="right")
        controls = ttk.Frame(outer)
        controls.pack(fill="x", pady=(0, 12))
        ttk.Label(controls, text="COMポート").pack(side="left")
        self.ports = ttk.Combobox(controls, textvariable=self.port, width=12, state="readonly")
        self.ports.pack(side="left", padx=8)
        self.ports.bind("<<ComboboxSelected>>", self.port_changed)
        self.refresh_btn = ttk.Button(controls, text="更新", command=self.refresh_ports)
        self.refresh_btn.pack(side="left", padx=(0, 8))
        self.connect_btn = ttk.Button(controls, text="カメラを読み込む", style="Accent.TButton", command=self.connect)
        self.connect_btn.pack(side="left")
        self.open_btn = ttk.Button(controls, text="BIN / CAMを開く", command=self.open_local)
        self.open_btn.pack(side="right")
        body = ttk.Panedwindow(outer, orient="horizontal")
        body.pack(fill="both", expand=True)
        left = ttk.Frame(body, padding=(0, 0, 10, 0))
        right = ttk.Frame(body, padding=(10, 0, 0, 0))
        body.add(left, weight=1)
        body.add(right, weight=3)
        ttk.Label(left, text="カメラ内の画像").pack(anchor="w", pady=(0, 5))
        select_row = ttk.Frame(left)
        select_row.pack(fill="x", pady=(0, 5))
        self.check_all_btn = ttk.Checkbutton(select_row, text="すべて選択", variable=self.all_checked, command=self.toggle_all)
        self.check_all_btn.pack(side="left")
        ttk.Label(select_row, textvariable=self.checked_status, style="Muted.TLabel").pack(side="right")
        table = ttk.Frame(left)
        table.pack(fill="both", expand=True)
        self.tree = ttk.Treeview(table, columns=("check", "number", "state"), show="headings", selectmode="browse", height=10)
        self.tree.heading("check", text="選択")
        self.tree.column("check", width=45, minwidth=40, stretch=False, anchor="center")
        self.tree.heading("number", text="画像番号")
        self.tree.heading("state", text="状態")
        self.tree.column("number", width=80, minwidth=65, stretch=False)
        self.tree.column("state", width=120, minwidth=80)
        sb = ttk.Scrollbar(table, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        self.tree.bind("<<TreeviewSelect>>", self.preview_selected)
        self.tree.bind("<Control-a>", self.select_all)
        self.tree.bind("<Button-1>", self.click_check)
        self.tree.bind("<space>", self.keyboard_check)
        self.selected_btn = ttk.Button(left, text="チェックした画像を取り込む", style="Accent.TButton", command=self.import_pictures)
        self.selected_btn.pack(fill="x", pady=(8, 4))
        ttk.Label(right, text="プレビュー / 独自デコード・320×240").pack(anchor="w", pady=(0, 5))
        self.preview = tk.Label(right, bg="#172425", fg="#b5c6c3", text="No image", font=("Segoe UI", 14))
        self.preview.pack(fill="both", expand=True)
        self.preview.bind("<Configure>", lambda e: self.redraw_preview())
        self.current_image = None
        ttk.Label(right, textvariable=self.details, style="Muted.TLabel", wraplength=530).pack(anchor="w", pady=(6, 4))
        options = ttk.Frame(outer)
        options.pack(fill="x", pady=(12, 5))
        ttk.Label(options, text="保存先").pack(side="left")
        self.path_entry = ttk.Entry(options, textvariable=self.destination)
        self.path_entry.pack(side="left", fill="x", expand=True, padx=8)
        self.browse_btn = ttk.Button(options, text="参照", command=self.browse)
        self.browse_btn.pack(side="left")
        self.folder_btn = ttk.Button(options, text="フォルダーを開く", command=self.open_folder)
        self.folder_btn.pack(side="left", padx=(6, 0))
        formats = ttk.Frame(outer)
        formats.pack(fill="x")
        ttk.Label(formats, text="保存形式：PNG（320×240）", style="Muted.TLabel").pack(side="left")
        ttk.Label(formats, text="通信速度 (bps)").pack(side="left", padx=(20, 5))
        self.speed_box = ttk.Combobox(formats, textvariable=self.baud, values=tuple(map(str, BAUD_CODES)), width=10, state="readonly")
        self.speed_box.pack(side="left")
        ttk.Label(formats, text="高速転送は実機未検証", style="Muted.TLabel").pack(side="left", padx=8)
        bottom = ttk.Frame(outer)
        bottom.pack(fill="x", pady=(10, 0))
        self.progress = ttk.Progressbar(bottom, mode="determinate", maximum=100)
        self.progress.pack(side="left", fill="x", expand=True)
        self.stop_btn = ttk.Button(bottom, text="中止", command=self.request_stop)
        self.stop_btn.pack(side="right", padx=(8, 0))
        ttk.Label(outer, textvariable=self.status, wraplength=900).pack(anchor="w", pady=(6, 0))
        self.update_controls()

    def set_state(self, obj, enabled):
        obj.configure(state="normal" if enabled else "disabled")

    def update_controls(self):
        for obj in (self.refresh_btn, self.connect_btn, self.open_btn, self.path_entry, self.browse_btn):
            self.set_state(obj, not self.busy)
        self.ports.configure(state="disabled" if self.busy else "readonly")
        ready = not self.busy and self.camera_port == self.port.get() and self.n > 0
        self.speed_box.configure(state="disabled" if self.busy else "readonly")
        self.set_state(self.selected_btn, ready and bool(self.checked))
        self.set_state(self.check_all_btn, ready)
        self.set_state(self.stop_btn, self.busy)

    def refresh_ports(self):
        try:
            from serial.tools import list_ports
            available = list(list_ports.comports())
            ports = [p.device for p in available]
            best = next((p.device for p in available if (p.vid, p.pid) == (0x0403, 0x6015)), None)
            self.ports["values"] = ports
            if self.port.get() not in ports and ports:
                self.port.set(best or ports[0])
            elif not self.camera_port and best and self.cfg.get("port") not in ports:
                self.port.set(best)
            if not ports:
                self.status.set("COMポートがありません。USB接続を確認してください。")
        except ImportError:
            self.status.set("pyserialが未導入です。起動手順に従ってください。")
        self.port_changed()

    def port_changed(self, event=None):
        if self.camera_port and self.camera_port != self.port.get():
            self.camera_port = None
            self.n = 0
            self.tree.delete(*self.tree.get_children())
            self.pictures.clear()
            self.checked.clear()
            self.sync_checks()
            self.connection.set("未接続")
            self.set_preview(None)
        self.update_controls()

    def track_geometry(self, event=None):
        if event is not None and event.widget is not self.root:
            return
        if self.root.state() == "normal" and self.root.winfo_width() >= 780 and self.root.winfo_height() >= 550:
            self.normal_geometry = self.root.geometry()

    def remember(self):
        self.track_geometry()
        save_config({"port": self.port.get(), "destination": self.destination.get(),
                     "baud": int(self.baud.get()), "geometry": self.normal_geometry,
                     "window_state": "zoomed" if self.root.state() == "zoomed" else "normal"})

    def launch(self, task):
        if self.busy:
            return
        self.busy = True
        self.stop.clear()
        self.progress["value"] = 0
        self.update_controls()
        def work():
            try:
                task()
            except Exception as e:
                self.events.put(("error", str(e) or type(e).__name__))
            finally:
                self.events.put(("idle",))
        threading.Thread(target=work, daemon=True).start()

    def connect(self):
        port = self.port.get()
        if not port:
            return
        self.camera_port = None
        self.n = 0
        self.pictures.clear()
        self.checked.clear()
        self.tree.delete(*self.tree.get_children())
        self.sync_checks()
        self.set_preview(None)
        self.status.set(f"{port}に接続中…")
        self.connection.set("接続確認中")
        self.remember()
        def task():
            with QV(port) as camera:
                count = camera.count()
            self.events.put(("count", port, count))
        self.launch(task)

    def sync_checks(self):
        for row in self.tree.get_children():
            self.tree.set(row, "check", "☑" if int(row) in self.checked else "☐")
        self.all_checked.set(bool(self.n) and len(self.checked) == self.n)
        self.check_all_btn.state(["alternate" if 0 < len(self.checked) < self.n else "!alternate"])
        self.checked_status.set(f"{len(self.checked)}/{self.n}枚選択")
        self.update_controls()

    def toggle_all(self):
        if self.busy:
            return
        self.checked = set(range(1, self.n+1)) if len(self.checked) != self.n else set()
        self.sync_checks()

    def select_all(self, event=None):
        if not self.busy:
            self.checked = set(range(1, self.n+1))
            self.sync_checks()
        return "break"

    def toggle_row(self, row):
        if row and not self.busy and self.camera_port == self.port.get():
            i = int(row)
            if i in self.checked:
                self.checked.remove(i)
            else:
                self.checked.add(i)
            self.sync_checks()

    def click_check(self, event):
        if self.tree.identify_region(event.x, event.y) == "cell" and self.tree.identify_column(event.x) == "#1":
            row = self.tree.identify_row(event.y)
            if row:
                self.tree.selection_set(row)
                self.tree.focus(row)
                self.toggle_row(row)
            return "break"

    def keyboard_check(self, event):
        self.toggle_row(self.tree.focus())
        return "break"

    def preview_selected(self, event=None):
        rows = self.tree.selection()
        if len(rows) == 1:
            i = int(rows[0])
            if i in self.pictures:
                image, path, size = self.pictures[i]
                self.set_preview(image)
                self.details.set(f"#{i:03}  •  320×240  •  {size:,} bytes (受信データ)\n{path.name}")
            else:
                self.set_preview(None)
                self.details.set(f"#{i:03} — 未取り込み。選択画像を取り込んでください。")

    def set_preview(self, image):
        self.current_image = image
        self.redraw_preview()

    def redraw_preview(self):
        if self.current_image is None:
            self.photo = None
            self.preview.configure(image="", text="No image")
            return
        # Integer enlargement prevents smoothing out the original pixel texture.
        w, h = self.preview.winfo_width(), self.preview.winfo_height()
        k = max(1, min(w // 320, h // 240, 4))
        image = self.current_image.resize((320*k, 240*k), Image.Resampling.NEAREST)
        self.photo = ImageTk.PhotoImage(image)
        self.preview.configure(image=self.photo, text="")

    def browse(self):
        value = filedialog.askdirectory(initialdir=self.destination.get())
        if value:
            self.destination.set(value)
            self.remember()

    def open_folder(self):
        try:
            path = self.last_folder or Path(self.destination.get())
            if not path.is_dir():
                raise OSError("まだ保存先フォルダーがありません。")
            os.startfile(str(path))
        except Exception as e:
            messagebox.showerror("保存先", str(e))

    def import_pictures(self):
        port = self.camera_port
        indices = sorted(self.checked)
        if not indices:
            messagebox.showinfo("画像選択", "取り込む画像を選択してください。")
            return
        dest, baud, expected = self.destination.get().strip(), int(self.baud.get()), self.n
        if not dest:
            messagebox.showerror("保存先", "保存先を入力してください。")
            return
        self.remember()
        def task():
            folder = make_batch(dest)
            self.events.put(("folder", folder))
            done = 0
            with QV(port) as camera:
                count = camera.count()
                if count != expected:
                    raise ProtocolError("カメラ内の枚数が変化しました。再読み込みしてください。")
                if baud != 9600:
                    self.events.put(("speed", baud, False))
                    camera.change_speed(baud)
                    if camera.count() != expected:
                        raise ProtocolError("高速通信への切り替えを確認できませんでした")
                self.events.put(("speed", baud, True))
                for idx in indices:
                    if self.stop.is_set():
                        break
                    self.events.put(("reading", idx, done, len(indices)))
                    started = time.monotonic()
                    raw = camera.picture(idx, lambda size: self.events.put(("bytes", idx, size, done, len(indices))))
                    elapsed = time.monotonic() - started
                    image, path = save_picture(folder, f"QV70_{idx:03}", raw)
                    done += 1
                    self.events.put(("picture", idx, image, path, len(raw), elapsed, done, len(indices)))
                if baud != 9600:
                    camera.change_speed(9600)
                    if camera.count() != expected:
                        raise ProtocolError("9600bpsへの復帰を確認できませんでした（保存済み画像は保持）")
            self.events.put(("finished", done, len(indices), folder))
        self.launch(task)

    def open_local(self):
        name = filedialog.askopenfilename(filetypes=[("QV image", "*.bin *.cam"), ("All files", "*.*")])
        if not name:
            return
        dest = self.destination.get().strip()
        if not dest:
            messagebox.showerror("保存先", "保存先を入力してください。")
            return
        def task():
            raw = read_local(name)
            folder = make_batch(dest)
            self.events.put(("folder", folder))
            image, path = save_picture(folder, Path(name).stem, raw)
            self.events.put(("local", image, path, len(raw)))
            self.events.put(("finished", 1, 1, folder))
        self.launch(task)

    def request_stop(self):
        self.stop.set()
        self.status.set("現在の画像の転送完了後に中止します。")

    def poll(self):
        try:
            while True:
                e = self.events.get_nowait()
                kind, *a = e
                if kind == "count":
                    self.camera_port, self.n = a
                    for i in range(1, self.n+1):
                        self.tree.insert("", "end", iid=str(i), values=("☑", f"{i:03}", "未取り込み"))
                    self.checked = set(range(1, self.n+1))
                    self.sync_checks()
                    self.connection.set(f"{self.camera_port} • {self.n}枚")
                    self.status.set(f"カメラから{self.n}枚を確認しました。")
                elif kind == "speed":
                    baud, confirmed = a
                    self.connection.set(f"{self.camera_port} • {baud}bps" if confirmed else f"{baud}bpsへ切替中")
                    self.status.set(f"{baud}bpsで通信確認済み" if confirmed else f"{baud}bpsを試行中…")
                elif kind == "folder":
                    self.last_folder = a[0]
                elif kind == "reading":
                    i, done, total = a
                    self.tree.set(str(i), "state", "転送中")
                    self.status.set(f"画像 #{i:03} を受信中（{done+1}/{total}）")
                elif kind == "bytes":
                    i, size, done, total = a
                    if not self.stop.is_set():
                        self.status.set(f"画像 #{i:03} 受信中：{size:,} bytes（{done+1}/{total}）")
                elif kind == "picture":
                    i, image, path, size, elapsed, done, total = a
                    self.pictures[i] = (image, path, size)
                    self.checked.discard(i)
                    self.sync_checks()
                    self.tree.set(str(i), "state", "保存済み")
                    self.set_preview(image)
                    self.details.set(f"#{i:03}  •  320×240  •  {size:,} bytes\n{elapsed:.1f}秒 / {size/max(elapsed,.001)/1024:.1f} KiB/s  •  {path.name}")
                    self.progress["value"] = done / total * 100
                elif kind == "local":
                    image, path, size = a
                    self.set_preview(image)
                    self.details.set(f"{path.name}  •  320×240  •  {size:,} bytes")
                elif kind == "finished":
                    done, total, folder = a
                    self.progress["value"] = done / total * 100
                    if self.camera_port:
                        self.connection.set(f"{self.camera_port} • {self.n}枚")
                    self.status.set(f"{done}/{total}枚を保存しました。  {folder}")
                elif kind == "error":
                    self.connection.set("要再確認")
                    self.camera_port = None
                    for i in self.tree.get_children():
                        if self.tree.set(i, "state") == "転送中":
                            self.tree.set(i, "state", "失敗")
                    self.status.set(a[0])
                    messagebox.showerror("処理に失敗しました", a[0] + "\n\n通信エラーの場合、VMware/QV-LINKを閉じ、カメラを電源OFF/ONして再読み込みしてください。速度を下げて再試行できます。保存済みの画像は消去されません。")
                elif kind == "idle":
                    self.busy = False
                    self.update_controls()
        except queue.Empty:
            pass
        self.root.after(80, self.poll)

    def close(self):
        if self.busy:
            self.request_stop()
            messagebox.showinfo("転送中", "現在の読み込みが終わってから閉じてください。")
            return
        self.remember()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    Studio(root)
    root.mainloop()
