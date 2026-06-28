import customtkinter as ctk

# ==========================================
# 1. LOGIKA BACKEND (TEXT EDITOR & STACK)
# ==========================================
class TextEditor:
    def __init__(self):
        self.text = ""
        # Inisialisasi dua stack untuk Undo dan Redo
        self.undo_stack = []
        self.redo_stack = []

    def write(self, new_text):
        """Menambahkan teks baru ke editor."""
        # Simpan kondisi (state) saat ini ke undo stack sebelum diubah
        self.undo_stack.append(self.text)
        
        # Tambahkan teks baru
        self.text += new_text
        
        # Kosongkan redo stack karena ada aksi penulisan baru
        self.redo_stack.clear()
        print("[+] Berhasil menambahkan teks ke Stack.")

    def undo(self):
        """Membatalkan aksi terakhir."""
        if not self.undo_stack:
            print("[!] Gagal: Tidak ada aksi yang bisa di-undo.")
            return
        
        # Simpan kondisi saat ini ke redo stack sebelum dikembalikan
        self.redo_stack.append(self.text)
        
        # Ambil kondisi sebelumnya dari undo stack (Pop)
        self.text = self.undo_stack.pop()
        print("[<] Undo berhasil dieksekusi.")

    def redo(self):
        """Mengembalikan aksi yang baru saja dibatalkan."""
        if not self.redo_stack:
            print("[!] Gagal: Tidak ada aksi yang bisa di-redo.")
            return
        
        # Simpan kondisi saat ini ke undo stack sebelum di-redo
        self.undo_stack.append(self.text)
        
        # Ambil kondisi dari redo stack (Pop)
        self.text = self.redo_stack.pop()
        print("[>] Redo berhasil dieksekusi.")

    def read(self):
        """Membaca teks keseluruhan."""
        return self.text


# ==========================================
# 2. TAMPILAN FRONTEND (GUI CUSTOMTKINTER)
# ==========================================
class AplikasiEditorGUI(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # Hubungkan ke logika backend TextEditor di atas
        self.editor = TextEditor()
        
        # Konfigurasi Jendela Utama Aplikasi
        self.title("UAS - Aplikasi Text Editor Modern (Undo-Redo Stack)")
        self.geometry("650x480")
        self.resizable(False, False) # Mengunci ukuran jendela agar rapi
        
        # Mengatur Tema (Dark Mode & Warna Biru Modern)
        ctk.set_appearance_mode("dark") 
        ctk.set_default_color_theme("blue")
        
        # --- ELEMEN UI ---
        
        # 1. Judul Aplikasi
        self.label_judul = ctk.CTkLabel(
            self, text="📝 TEXT EDITOR WITH STACK", 
            font=("Helvetica", 24, "bold"), text_color="#1FB5FF"
        )
        self.label_judul.pack(pady=(25, 5))
        
        # Sub-judul Deskripsi Project
        self.label_sub = ctk.CTkLabel(
            self, text="Implementasi Struktur Data Stack untuk Fitur Undo & Redo", 
            font=("Helvetica", 12, "italic"), text_color="gray"
        )
        self.label_sub.pack(pady=(0, 15))
        
        # 2. Kotak Teks Utama (Display Hasil Akhir - Read Only)
        self.teks_display = ctk.CTkTextbox(
            self, width=550, height=200, 
            font=("Consolas", 15), state="disabled",
            border_width=2, border_color="#3A3A3A"
        )
        self.teks_display.pack(pady=10)
        
        # 3. Frame Area Input Teks Baru
        self.frame_input = ctk.CTkFrame(self, fg_color="transparent")
        self.frame_input.pack(pady=10)
        
        self.entry_teks = ctk.CTkEntry(
            self.frame_input, width=380, height=35,
            placeholder_text="Ketik kata/kalimat baru di sini..."
        )
        self.entry_teks.pack(side="left", padx=(0, 10))
        
        self.btn_tambah = ctk.CTkButton(
            self.frame_input, text="Write (Ketik)", 
            height=35, font=("Helvetica", 13, "bold"),
            command=self.tambah_teks
        )
        self.btn_tambah.pack(side="left")
        
        # 4. Frame Area Tombol Kendali (Undo & Redo)
        self.frame_tombol = ctk.CTkFrame(self, fg_color="transparent")
        self.frame_tombol.pack(pady=15)
        
        # Tombol Undo (Warna Merah Lembut)
        self.btn_undo = ctk.CTkButton(
            self.frame_tombol, text="⏪ UNDO", width=150, height=40,
            font=("Helvetica", 13, "bold"),
            fg_color="#C0392B", hover_color="#962D22",
            command=self.undo_aksi
        )
        self.btn_undo.pack(side="left", padx=20)
        
        # Tombol Redo (Warna Hijau Lembut)
        self.btn_redo = ctk.CTkButton(
            self.frame_tombol, text="REDO ⏩", width=150, height=40,
            font=("Helvetica", 13, "bold"),
            fg_color="#27AE60", hover_color="#1E8449",
            command=self.redo_aksi
        )
        self.btn_redo.pack(side="left", padx=20)
        
        # Perbarui tampilan layar saat pertama kali dibuka
        self.update_layar()

    # --- FUNGSI JEMBATAN (KONTROLLER) ---
    
    def update_layar(self):
        """Mengambil teks terbaru dari backend dan menampilkannya di UI."""
        # Buka kunci textbox agar bisa dimodifikasi oleh sistem
        self.teks_display.configure(state="normal")
        self.teks_display.delete("1.0", "end")
        
        # Ambil data dari fungsi read() backend
        teks_sekarang = self.editor.read()
        
        # Jika teks kosong, beri penanda visual agar UX lebih baik
        if teks_sekarang == "":
            self.teks_display.insert("1.0", "(Editor Kosong - Silakan ketik teks di bawah)")
        else:
            self.teks_display.insert("1.0", teks_sekarang)
            
        # Kunci kembali textbox agar pengguna tidak bisa mengetik langsung di area display
        self.teks_display.configure(state="disabled")

    def tambah_teks(self):
        """Menjalankan fungsi write dari backend berdasarkan input user."""
        teks_baru = self.entry_teks.get()
        if teks_baru.strip() != "": # Memastikan input tidak hanya spasi kosong
            self.editor.write(teks_baru)
            self.entry_teks.delete(0, "end") # Bersihkan kolom input setelah tombol ditekan
            self.update_layar()

    def undo_aksi(self):
        """Menjalankan fungsi undo dari backend."""
        self.editor.undo()
        self.update_layar()

    def redo_aksi(self):
        """Menjalankan fungsi redo dari backend."""
        self.editor.redo()
        self.update_layar()


# ==========================================
# 3. ENTRY POINT UNTUK MENJALANKAN PROGRAM
# ==========================================
if __name__ == "__main__":
    app = AplikasiEditorGUI()
    app.mainloop()