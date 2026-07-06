"""
=============================================================
  EDITOR TEKS SEDERHANA — UNDO & REDO MENGGUNAKAN STACK
=============================================================
  Mata Kuliah : Struktur Data
  Konsep      : Stack (LIFO — Last In, First Out)
  Library     : tkinter (GUI bawaan Python)
  Author      : M Fharas Pratama/Aldi Kruniawan/Ahmad Meizacky
=============================================================

PENJELASAN LOGIKA:
------------------
1. STACK (Tumpukan)
   Stack adalah struktur data LIFO (Last In, First Out).
   Elemen terakhir yang dimasukkan (push) adalah elemen
   pertama yang dikeluarkan (pop).

   Operasi dasar:
   - push(item)  → simpan item ke tumpukan paling atas
   - pop()       → ambil & hapus item teratas
   - peek()      → lihat item teratas tanpa menghapus
   - is_empty()  → cek apakah stack kosong

2. DUA STACK UNTUK UNDO-REDO
   - undo_stack : menyimpan state SEBELUM perubahan
   - redo_stack : menyimpan state yang DIBATALKAN

3. ALUR KERJA (TANPA TIMER — berbasis pemicu tombol):
   a) Mengetik karakter biasa (huruf/angka):
      → hanya update tampilan, BELUM disimpan ke stack

   b) Menekan tombol pemicu — Spasi, Enter, Tanda Baca, atau Hapus
      (Backspace/Delete):
      → simpan state SEBELUM tombol itu diproses ke undo_stack (push)
      → kosongkan redo_stack (karena ada percabangan baru)
      → dengan begini, undo_stack berisi "per kata/per aksi",
        bukan per jeda waktu 500ms

   c) Undo ditekan:
      → push state aktif ke redo_stack
      → pop dari undo_stack → kembalikan ke editor

   d) Redo ditekan:
      → push state aktif ke undo_stack
      → pop dari redo_stack → kembalikan ke editor
"""

import tkinter as tk
from tkinter import font as tkfont
from tkinter import filedialog
import sys
import os


# ═══════════════════════════════════════════════════════════════
#  KELAS STACK — Implementasi struktur data tumpukan (LIFO)
# ═══════════════════════════════════════════════════════════════

class Stack:
    """
    Implementasi Stack menggunakan list Python.
    Bersifat LIFO: elemen terakhir masuk = pertama keluar.
    """

    def __init__(self, max_size=50):
        self._items = []
        self.max_size = max_size

    def push(self, item):
        if len(self._items) >= self.max_size:
            self._items.pop(0)
        self._items.append(item)

    def pop(self):
        if self.is_empty():
            return None
        return self._items.pop()

    def peek(self):
        if self.is_empty():
            return None
        return self._items[-1]

    def is_empty(self):
        return len(self._items) == 0

    def size(self):
        return len(self._items)

    def clear(self):
        self._items.clear()

    def to_list(self):
        return list(self._items)


# ═══════════════════════════════════════════════════════════════
#  KELAS EDITOR TEKS — GUI tema terang (Word-style)
# ═══════════════════════════════════════════════════════════════

class TextEditorApp:

    # ── Palet warna tema TERANG (Microsoft Word style) ─────────
    C = {
        "bg_root":       "#F3F3F3",   # abu-abu sangat muda (bg utama)
        "bg_toolbar":    "#FFFFFF",   # toolbar putih bersih
        "bg_editor":     "#FFFFFF",   # area teks putih
        "bg_panel":      "#FAFAFA",   # panel kanan off-white
        "bg_panel_hdr":  "#F0F0F0",   # header panel
        "bg_card":       "#FFFFFF",   # kartu stack normal
        "bg_card_top":   "#EEF2FF",   # kartu TOP (biru sangat muda)
        "bg_statusbar":  "#FFFFFF",   # status bar putih
        "bg_btn_undo":   "#5B5EA6",   # biru-ungu tombol undo
        "bg_btn_redo":   "#2E7D9F",   # biru tombol redo
        "bg_btn_danger": "#C0392B",   # merah tombol hapus
        "bg_btn_neutral":"#6B7280",   # abu tombol salin/simpan
        "bg_btn_hover":  "#4A4D8A",   # hover
        "accent_purple": "#5B5EA6",   # ungu utama
        "accent_blue":   "#2E7D9F",   # biru
        "accent_green":  "#1A7A4A",   # hijau status
        "accent_red":    "#C0392B",   # merah
        "accent_orange": "#B7560A",   # oranye warning
        "border":        "#D1D5DB",   # garis tepi abu-abu
        "border_strong": "#9CA3AF",   # garis tepi lebih tegas
        "text_main":     "#111111",   # teks editor (hitam pekat)
        "text_primary":  "#1F2937",   # teks UI utama (hampir hitam)
        "text_secondary":"#4B5563",   # teks sekunder (abu gelap)
        "text_muted":    "#9CA3AF",   # teks redup
        "text_white":    "#FFFFFF",   # teks di atas tombol berwarna
        "shadow":        "#E5E7EB",   # bayangan ringan
    }

    def __init__(self, root):
        self.root = root
        self.root.title("Editor Teks — Undo & Redo Stack")
        self.root.geometry("1150x740")
        self.root.minsize(900, 600)
        self.root.configure(bg=self.C["bg_root"])

        # PERBAIKAN: pemanggilan SetProcessDpiAwareness dobel dihapus dari
        # sini. Sebelumnya dipanggil lagi di __init__ ini SETELAH root
        # window sudah dibuat di blok __main__ — pemanggilan kedua ini
        # tidak efektif (window sudah terlanjur dibuat) dan di Windows
        # umumnya melempar exception yang cuma ditelan oleh `except: pass`.
        # DPI awareness sudah cukup diatur SEKALI di blok __main__, sebelum
        # tk.Tk() dipanggil.

        self.undo_stack = Stack(max_size=50)
        self.redo_stack = Stack(max_size=50)

        self._last_saved_text = ""
        self._is_undoredo = False
        self._placeholder_active = False
        self._backspace_streak = False  # BARU: lacak rangkaian backspace/delete beruntun

        self._setup_fonts()
        self._build_ui()

        self.undo_stack.push("")
        self._last_saved_text = ""
        self._refresh_stack_display()
        self._update_buttons()
        self._update_statusbar()

    # ── Font ────────────────────────────────────────────────────
    def _setup_fonts(self):
        # Pilih font yang paling tajam tersedia di sistem
        available = list(tkfont.families())

        # Font untuk area editor teks
        for f in ["Calibri", "Segoe UI", "Arial", "Helvetica"]:
            if f in available:
                self.font_editor = tkfont.Font(family=f, size=13)
                break
        else:
            self.font_editor = tkfont.Font(family="TkDefaultFont", size=13)

        # Font UI umum
        for f in ["Segoe UI", "Arial", "Helvetica"]:
            if f in available:
                self.font_ui      = tkfont.Font(family=f, size=10)
                self.font_ui_bold = tkfont.Font(family=f, size=10, weight="bold")
                self.font_title   = tkfont.Font(family=f, size=11, weight="bold")
                self.font_label   = tkfont.Font(family=f, size=9)
                self.font_stack   = tkfont.Font(family=f, size=9)
                self.font_counter = tkfont.Font(family=f, size=20, weight="bold")
                self.font_btn     = tkfont.Font(family=f, size=10, weight="bold")
                break
        else:
            self.font_ui      = tkfont.Font(family="TkDefaultFont", size=10)
            self.font_ui_bold = tkfont.Font(family="TkDefaultFont", size=10, weight="bold")
            self.font_title   = tkfont.Font(family="TkDefaultFont", size=11, weight="bold")
            self.font_label   = tkfont.Font(family="TkDefaultFont", size=9)
            self.font_stack   = tkfont.Font(family="TkDefaultFont", size=9)
            self.font_counter = tkfont.Font(family="TkDefaultFont", size=20, weight="bold")
            self.font_btn     = tkfont.Font(family="TkDefaultFont", size=10, weight="bold")

    # ── Bangun UI ───────────────────────────────────────────────
    def _build_ui(self):
        self._build_toolbar()

        content = tk.Frame(self.root, bg=self.C["bg_root"])
        content.pack(fill=tk.BOTH, expand=True, padx=14, pady=(0, 8))

        left = tk.Frame(content, bg=self.C["bg_root"])
        left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Divider vertikal
        tk.Frame(content, bg=self.C["border"], width=1).pack(
            side=tk.LEFT, fill=tk.Y, padx=(10, 0))

        right = tk.Frame(content, bg=self.C["bg_panel"], width=280)
        right.pack(side=tk.RIGHT, fill=tk.Y, padx=(0, 0))
        right.pack_propagate(False)

        self._build_editor(left)
        self._build_stack_panel(right)
        self._build_statusbar()

    # ── Toolbar ─────────────────────────────────────────────────
    def _build_toolbar(self):
        # Shadow bawah toolbar
        shadow = tk.Frame(self.root, bg=self.C["shadow"], height=2)

        bar = tk.Frame(self.root, bg=self.C["bg_toolbar"], pady=10)
        bar.pack(fill=tk.X, padx=0, pady=0)
        shadow.pack(fill=tk.X)

        inner = tk.Frame(bar, bg=self.C["bg_toolbar"])
        inner.pack(padx=16, fill=tk.X)

        # Judul
        tk.Label(inner, text="📝  Editor Teks",
                 bg=self.C["bg_toolbar"],
                 fg=self.C["accent_purple"],
                 font=self.font_title).pack(side=tk.LEFT, padx=(0, 18))

        # Separator vertikal
        tk.Frame(inner, bg=self.C["border"], width=1, height=28).pack(
            side=tk.LEFT, padx=8, pady=2)

        # Tombol Undo / Redo
        self.btn_undo = self._make_btn(
            inner, "↩  Undo", self.do_undo,
            bg=self.C["bg_btn_undo"], fg=self.C["text_white"])
        self.btn_redo = self._make_btn(
            inner, "↪  Redo", self.do_redo,
            bg=self.C["bg_btn_redo"], fg=self.C["text_white"])

        tk.Frame(inner, bg=self.C["border"], width=1, height=28).pack(
            side=tk.LEFT, padx=8, pady=2)

        self._make_btn(inner, "🗑  Hapus Semua", self.clear_all,
                       bg=self.C["bg_btn_danger"], fg=self.C["text_white"])
        self._make_btn(inner, "📋  Salin", self.copy_text,
                       bg=self.C["bg_btn_neutral"], fg=self.C["text_white"])
        self._make_btn(inner, "💾  Simpan", self.save_file,
                       bg=self.C["bg_btn_neutral"], fg=self.C["text_white"])

        # Hint shortcut di kanan
        tk.Label(inner,
                 text="Ctrl+Z  Undo   │   Ctrl+Y  Redo   │   Ctrl+S  Simpan",
                 bg=self.C["bg_toolbar"],
                 fg=self.C["text_muted"],
                 font=self.font_label).pack(side=tk.RIGHT)

        self.root.bind("<Control-z>", lambda e: self.do_undo())
        self.root.bind("<Control-y>", lambda e: self.do_redo())
        self.root.bind("<Control-s>", lambda e: self.save_file())

    def _make_btn(self, parent, text, cmd, bg, fg):
        btn = tk.Button(
            parent, text=text, command=cmd,
            bg=bg, fg=fg,
            activebackground=self.C["bg_btn_hover"],
            activeforeground=self.C["text_white"],
            relief=tk.FLAT, bd=0,
            font=self.font_btn,
            padx=14, pady=6,
            cursor="hand2"
        )
        btn.pack(side=tk.LEFT, padx=3)
        orig = bg
        btn.bind("<Enter>", lambda e, b=btn, o=orig: b.config(bg=self._darken(o)))
        btn.bind("<Leave>", lambda e, b=btn, o=orig: b.config(bg=o))
        return btn

    def _darken(self, hex_color):
        """Gelap-kan warna sedikit untuk efek hover."""
        hex_color = hex_color.lstrip("#")
        r, g, b = int(hex_color[0:2], 16), int(hex_color[2:4], 16), int(hex_color[4:6], 16)
        r, g, b = max(0, r - 30), max(0, g - 30), max(0, b - 30)
        return f"#{r:02x}{g:02x}{b:02x}"

    # ── Area Editor ─────────────────────────────────────────────
    def _build_editor(self, parent):
        hdr = tk.Frame(parent, bg=self.C["bg_root"])
        hdr.pack(fill=tk.X, pady=(8, 4))
        tk.Label(hdr, text="✏  Area Teks",
                 bg=self.C["bg_root"],
                 fg=self.C["text_secondary"],
                 font=self.font_ui_bold).pack(side=tk.LEFT)

        # Frame dengan border
        editor_frame = tk.Frame(parent,
                                bg=self.C["border_strong"],
                                bd=1, relief=tk.FLAT)
        editor_frame.pack(fill=tk.BOTH, expand=True)

        scrollbar = tk.Scrollbar(editor_frame,
                                 bg=self.C["shadow"],
                                 troughcolor=self.C["bg_root"],
                                 bd=0, width=12,
                                 relief=tk.FLAT)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.text_area = tk.Text(
            editor_frame,
            bg=self.C["bg_editor"],
            fg=self.C["text_main"],
            insertbackground=self.C["accent_purple"],
            selectbackground="#C7D2FE",
            selectforeground=self.C["text_primary"],
            font=self.font_editor,
            relief=tk.FLAT, bd=0,
            padx=20, pady=16,
            wrap=tk.WORD,
            yscrollcommand=scrollbar.set,
            undo=False,
            spacing1=2,   # spasi antar baris (membuat teks lebih tajam & rapi)
            spacing3=2,
        )
        self.text_area.pack(fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.text_area.yview)

        self.text_area.bind("<KeyPress>", self._on_key_press)
        self.text_area.bind("<ButtonRelease>", self._on_text_change)

        self._show_placeholder()
        self.text_area.bind("<FocusIn>",  self._clear_placeholder)
        self.text_area.bind("<FocusOut>", self._show_placeholder)

    def _show_placeholder(self, event=None):
        if self.text_area.get("1.0", tk.END).strip() == "":
            self._placeholder_active = True
            self.text_area.insert("1.0",
                "Mulai mengetik di sini...\n\n"
                "Setiap perubahan otomatis tersimpan ke Undo Stack.\n"
                "Gunakan Undo ↩ (Ctrl+Z) untuk kembali ke state sebelumnya.")
            self.text_area.config(fg=self.C["text_muted"])

    def _clear_placeholder(self, event=None):
        if self._placeholder_active:
            self._placeholder_active = False
            self.text_area.delete("1.0", tk.END)
            self.text_area.config(fg=self.C["text_main"])

    # ── Panel Stack ─────────────────────────────────────────────
    def _build_stack_panel(self, parent):
        # Header
        hdr = tk.Frame(parent, bg=self.C["bg_panel_hdr"], pady=10)
        hdr.pack(fill=tk.X)
        tk.Label(hdr, text="  🗂  Visualisasi Stack",
                 bg=self.C["bg_panel_hdr"],
                 fg=self.C["accent_purple"],
                 font=self.font_title).pack(side=tk.LEFT, padx=8)

        tk.Frame(parent, bg=self.C["border"], height=1).pack(fill=tk.X)

        # Counter kartu
        cf = tk.Frame(parent, bg=self.C["bg_panel"], pady=8)
        cf.pack(fill=tk.X, padx=10)

        uc = tk.Frame(cf, bg=self.C["bg_card_top"],
                      relief=tk.FLAT, bd=0, pady=8)
        uc.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 4))
        tk.Label(uc, text="Undo Stack",
                 bg=self.C["bg_card_top"],
                 fg=self.C["accent_purple"],
                 font=self.font_label).pack()
        self.lbl_undo_count = tk.Label(uc, text="1",
                 bg=self.C["bg_card_top"],
                 fg=self.C["accent_purple"],
                 font=self.font_counter)
        self.lbl_undo_count.pack()

        rc = tk.Frame(cf, bg="#EFF6FF",
                      relief=tk.FLAT, bd=0, pady=8)
        rc.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(4, 0))
        tk.Label(rc, text="Redo Stack",
                 bg="#EFF6FF",
                 fg=self.C["accent_blue"],
                 font=self.font_label).pack()
        self.lbl_redo_count = tk.Label(rc, text="0",
                 bg="#EFF6FF",
                 fg=self.C["accent_blue"],
                 font=self.font_counter)
        self.lbl_redo_count.pack()

        tk.Frame(parent, bg=self.C["border"], height=1).pack(fill=tk.X, pady=(8,0))

        # ── Undo Stack list ──────────────────────────────────────
        tk.Label(parent, text="▲  UNDO STACK  (state sebelumnya)",
                 bg=self.C["bg_panel"],
                 fg=self.C["accent_purple"],
                 font=self.font_label).pack(anchor=tk.W, padx=10, pady=(8, 3))

        uf = tk.Frame(parent, bg=self.C["bg_panel"])
        uf.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 4))

        self.undo_canvas = tk.Canvas(uf, bg=self.C["bg_panel"],
                                     bd=0, highlightthickness=0)
        us = tk.Scrollbar(uf, orient=tk.VERTICAL,
                          command=self.undo_canvas.yview)
        self.undo_inner = tk.Frame(self.undo_canvas, bg=self.C["bg_panel"])
        self.undo_canvas.create_window((0,0), window=self.undo_inner, anchor=tk.NW)
        self.undo_canvas.configure(yscrollcommand=us.set)
        self.undo_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        us.pack(side=tk.RIGHT, fill=tk.Y)
        self.undo_inner.bind("<Configure>",
            lambda e: self.undo_canvas.configure(
                scrollregion=self.undo_canvas.bbox("all")))

        tk.Frame(parent, bg=self.C["border"], height=1).pack(fill=tk.X, padx=10)

        # ── Redo Stack list ──────────────────────────────────────
        tk.Label(parent, text="▼  REDO STACK  (state dibatalkan)",
                 bg=self.C["bg_panel"],
                 fg=self.C["accent_blue"],
                 font=self.font_label).pack(anchor=tk.W, padx=10, pady=(8, 3))

        rf = tk.Frame(parent, bg=self.C["bg_panel"])
        rf.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))

        self.redo_canvas = tk.Canvas(rf, bg=self.C["bg_panel"],
                                     bd=0, highlightthickness=0)
        rs = tk.Scrollbar(rf, orient=tk.VERTICAL,
                          command=self.redo_canvas.yview)
        self.redo_inner = tk.Frame(self.redo_canvas, bg=self.C["bg_panel"])
        self.redo_canvas.create_window((0,0), window=self.redo_inner, anchor=tk.NW)
        self.redo_canvas.configure(yscrollcommand=rs.set)
        self.redo_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        rs.pack(side=tk.RIGHT, fill=tk.Y)
        self.redo_inner.bind("<Configure>",
            lambda e: self.redo_canvas.configure(
                scrollregion=self.redo_canvas.bbox("all")))

    # ── Status Bar ──────────────────────────────────────────────
    def _build_statusbar(self):
        tk.Frame(self.root, bg=self.C["border"], height=1).pack(fill=tk.X)
        bar = tk.Frame(self.root, bg=self.C["bg_statusbar"], pady=5)
        bar.pack(fill=tk.X, side=tk.BOTTOM)

        inner = tk.Frame(bar, bg=self.C["bg_statusbar"])
        inner.pack(padx=16, fill=tk.X)

        self.lbl_chars   = self._si(inner, "Karakter: 0")
        self._ss(inner)
        self.lbl_words   = self._si(inner, "Kata: 0")
        self._ss(inner)
        self.lbl_lines   = self._si(inner, "Baris: 1")
        self._ss(inner)
        self.lbl_history = self._si(inner, "Total Stack: 1 state")
        self._ss(inner)
        self.lbl_status  = self._si(inner, "Siap", fg=self.C["accent_green"])

        tk.Label(inner,
                 text="Editor Teks  |  Struktur Data — Stack",
                 bg=self.C["bg_statusbar"],
                 fg=self.C["text_muted"],
                 font=self.font_label).pack(side=tk.RIGHT)

    def _si(self, p, t, fg=None):
        l = tk.Label(p, text=t,
                     bg=self.C["bg_statusbar"],
                     fg=fg or self.C["text_secondary"],
                     font=self.font_label)
        l.pack(side=tk.LEFT, padx=5, pady=2)
        return l

    def _ss(self, p):
        tk.Label(p, text="│",
                 bg=self.C["bg_statusbar"],
                 fg=self.C["text_muted"],
                 font=self.font_label).pack(side=tk.LEFT)

    # ── Logika Inti ─────────────────────────────────────────────
    def _get_text(self):
        # PERBAIKAN: kalau placeholder sedang tampil, konten "asli" dianggap
        # kosong. Sebelumnya fungsi ini ikut membaca teks placeholder,
        # sehingga bisa ter-push ke undo/redo stack atau tersimpan ke file.
        if self._placeholder_active:
            return ""
        return self.text_area.get("1.0", tk.END)[:-1]

    def _set_text(self, text):
        self._is_undoredo = True
        self.text_area.config(fg=self.C["text_main"])
        self._placeholder_active = False
        self._backspace_streak = False  # reset rangkaian backspace setiap kali state diganti programatis
        self.text_area.delete("1.0", tk.END)
        self.text_area.insert("1.0", text)
        self._is_undoredo = False
        # Kalau hasil undo/redo/clear membuat editor kosong dan editor
        # sedang tidak fokus, tampilkan lagi hint placeholder-nya supaya
        # tidak muncul kotak kosong tanpa petunjuk.
        if text == "" and self.root.focus_get() != self.text_area:
            self._show_placeholder()

    # Karakter yang dianggap "tanda baca" sebagai pemicu penyimpanan stack
    _PUNCTUATION = set(".,!?;:\"'()[]{}-/\\")

    def _is_trigger_key(self, event):
        """
        Cek apakah tombol yang ditekan adalah salah satu pemicu
        penyimpanan otomatis ke stack:
          - Spasi
          - Enter (Return)
          - Tanda Baca (. , ! ? ; : ' " ( ) [ ] { } - / \\ dst)
          - Hapus (BackSpace / Delete)
        """
        keysym = event.keysym

        if keysym in ("space", "Return", "KP_Enter"):
            return True
        if keysym in ("BackSpace", "Delete"):
            return True
        if event.char and event.char in self._PUNCTUATION:
            return True
        return False

    def _on_key_press(self, event=None):
        if self._is_undoredo or self._placeholder_active:
            return

        # Update status bar untuk setiap ketukan (karakter, navigasi, dll)
        self.root.after_idle(self._update_statusbar)

        if not self._is_trigger_key(event):
            # Karakter biasa mengetuk mengakhiri rangkaian backspace (jika ada)
            self._backspace_streak = False
            return

        is_delete_key = event.keysym in ("BackSpace", "Delete")

        # PERBAIKAN: sebelumnya SETIAP backspace/delete dianggap aksi
        # terpisah (push ke stack satu per satu), sehingga undo saat
        # mengetik terasa "per kata" tapi undo saat menghapus terasa
        # "per huruf" — tidak konsisten. Sekarang, selama backspace/delete
        # ditekan BERUNTUN, hanya backspace PERTAMA yang memicu push;
        # sisanya digabung jadi satu aksi undo yang sama.
        if is_delete_key and self._backspace_streak:
            return

        # Simpan STATE SEBELUM tombol pemicu ini diproses oleh widget Text,
        # supaya undo nantinya mengembalikan ke kondisi sebelum spasi/
        # enter/tanda-baca/hapus tersebut ditekan (push per kata/per aksi).
        current = self._get_text()
        if current != self._last_saved_text:
            self.undo_stack.push(self._last_saved_text)
            self.redo_stack.clear()
            self._last_saved_text = current
            self._refresh_stack_display()
            self._update_buttons()
            self._set_status("Tersimpan ke stack ✓", self.C["accent_green"])

        self._backspace_streak = is_delete_key

    def _on_text_change(self, event=None):
        # Dipakai untuk event non-keyboard (mis. ButtonRelease/klik mouse)
        if self._is_undoredo or self._placeholder_active:
            return
        # Klik mouse memindahkan kursor -> anggap rangkaian backspace usai
        self._backspace_streak = False
        self._update_statusbar()

    def do_undo(self):
        if self.undo_stack.is_empty():
            self._set_status("Tidak ada yang bisa di-undo", self.C["accent_red"])
            return
        current = self._get_text()
        self.redo_stack.push(current)
        previous = self.undo_stack.pop()
        self._set_text(previous)
        self._last_saved_text = previous
        self._refresh_stack_display()
        self._update_buttons()
        self._update_statusbar()
        self._set_status("Undo ↩  kembali ke state sebelumnya", self.C["accent_purple"])

    def do_redo(self):
        if self.redo_stack.is_empty():
            self._set_status("Tidak ada yang bisa di-redo", self.C["accent_red"])
            return
        current = self._get_text()
        self.undo_stack.push(current)
        nxt = self.redo_stack.pop()
        self._set_text(nxt)
        self._last_saved_text = nxt
        self._refresh_stack_display()
        self._update_buttons()
        self._update_statusbar()
        self._set_status("Redo ↪  perubahan diulangi", self.C["accent_blue"])

    def clear_all(self):
        if self._placeholder_active or self._get_text() == "":
            return
        # PERBAIKAN: sebelumnya fungsi ini push ke undo_stack DUA KALI
        # (state lama tersimpan + state saat ini), sehingga satu klik
        # "Hapus Semua" butuh dua kali Undo untuk kembali normal.
        # Sekarang cukup satu push: state tepat sebelum dihapus.
        current = self._get_text()
        self.undo_stack.push(current)
        self.redo_stack.clear()
        self._set_text("")
        self._last_saved_text = ""
        self._refresh_stack_display()
        self._update_buttons()
        self._update_statusbar()
        self._set_status("Teks dihapus — Undo untuk memulihkan", self.C["accent_orange"])

    def copy_text(self):
        t = self._get_text()
        if not t.strip() or self._placeholder_active:
            return
        self.root.clipboard_clear()
        self.root.clipboard_append(t)
        self._set_status("Teks disalin ke clipboard ✓", self.C["accent_green"])

    def save_file(self, event=None):
        # PERBAIKAN: sebelumnya tidak ada pengecekan placeholder di sini,
        # jadi kalau user klik "Simpan"/Ctrl+S tanpa pernah mengetik apa
        # pun, teks hint placeholder ikut tersimpan ke file.
        if self._placeholder_active:
            self._set_status("Tidak ada teks untuk disimpan", self.C["accent_red"])
            return
        t = self._get_text()
        path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
            title="Simpan File"
        )
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write(t)
            self._set_status(f"Tersimpan: {os.path.basename(path)}", self.C["accent_green"])

    # ── Refresh Tampilan Stack ───────────────────────────────────
    def _refresh_stack_display(self):
        self.lbl_undo_count.config(text=str(self.undo_stack.size()))
        self.lbl_redo_count.config(text=str(self.redo_stack.size()))

        for w in self.undo_inner.winfo_children():
            w.destroy()
        for w in self.redo_inner.winfo_children():
            w.destroy()

        self._render_items(self.undo_inner,
                           self.undo_stack.to_list(),
                           self.C["accent_purple"],
                           self.C["bg_card_top"])
        self._render_items(self.redo_inner,
                           self.redo_stack.to_list(),
                           self.C["accent_blue"],
                           "#EFF6FF")

    def _render_items(self, frame, items, accent, top_bg):
        if not items:
            tk.Label(frame, text="— kosong —",
                     bg=self.C["bg_panel"],
                     fg=self.C["text_muted"],
                     font=self.font_label).pack(pady=10)
            return

        for i, item in enumerate(reversed(items)):
            is_top = (i == 0)
            idx = len(items) - i

            card = tk.Frame(frame,
                            bg=top_bg if is_top else self.C["bg_card"],
                            relief=tk.FLAT, bd=0,
                            highlightthickness=1,
                            highlightbackground=accent if is_top else self.C["border"])
            card.pack(fill=tk.X, pady=2, ipady=5, ipadx=6)

            row = tk.Frame(card, bg=card.cget("bg"))
            row.pack(fill=tk.X, padx=6)

            tk.Label(row, text=f"#{idx}",
                     bg=card.cget("bg"),
                     fg=accent if is_top else self.C["text_muted"],
                     font=self.font_ui_bold).pack(side=tk.LEFT)

            if is_top:
                tk.Label(row, text=" ◀ TOP",
                         bg=card.cget("bg"),
                         fg=accent,
                         font=self.font_label).pack(side=tk.LEFT)

            preview = self._preview(item)
            tk.Label(card, text=preview,
                     bg=card.cget("bg"),
                     fg=self.C["text_primary"] if is_top else self.C["text_secondary"],
                     font=self.font_stack,
                     anchor=tk.W, justify=tk.LEFT,
                     wraplength=230).pack(fill=tk.X, padx=6, pady=(2, 0))

    def _preview(self, text, max_len=55):
        if not text:
            return "(kosong)"
        text = text.replace("\n", "↵ ").replace("\t", "→ ")
        return text[:max_len] + "…" if len(text) > max_len else text

    def _update_buttons(self):
        self.btn_undo.config(
            state=tk.NORMAL if not self.undo_stack.is_empty() else tk.DISABLED)
        self.btn_redo.config(
            state=tk.NORMAL if not self.redo_stack.is_empty() else tk.DISABLED)

    def _update_statusbar(self):
        if self._placeholder_active:
            return
        text = self._get_text()
        self.lbl_chars.config(text=f"Karakter: {len(text)}")
        self.lbl_words.config(text=f"Kata: {len(text.split()) if text.strip() else 0}")
        self.lbl_lines.config(text=f"Baris: {text.count(chr(10)) + 1 if text else 1}")
        total = self.undo_stack.size() + self.redo_stack.size()
        self.lbl_history.config(text=f"Total Stack: {total} state")

    def _set_status(self, text, color=None):
        self.lbl_status.config(text=text, fg=color or self.C["accent_green"])


# ═══════════════════════════════════════════════════════════════
#  ENTRY POINT
# ═══════════════════════════════════════════════════════════════

if __name__ == "__main__":
    # Aktifkan DPI awareness SEBELUM membuat window (khusus Windows)
    # agar teks tidak buram di layar HiDPI / scaling display
    if sys.platform == "win32":
        try:
            from ctypes import windll
            try:
                windll.shcore.SetProcessDpiAwareness(2)  # Per-monitor DPI
            except Exception:
                windll.user32.SetProcessDPIAware()       # Fallback
        except Exception:
            pass

    root = tk.Tk()

    # Scaling tkinter internal untuk HiDPI
    try:
        root.tk.call("tk", "scaling", 1.5)
    except Exception:
        pass

    app = TextEditorApp(root)
    root.mainloop()
