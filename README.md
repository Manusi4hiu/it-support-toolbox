# IT Ops CLI Tools

Interactive CLI tools untuk kebutuhan operasional IT di Windows.
**Author:** manusi4hiu | **Version:** 1.0.0

---

## Prerequisites

- Python 3.10+
- Windows OS

## Instalasi

```powershell
# 1. Clone / download project ke folder ini
# 2. Install dependencies
pip install -r requirements.txt
```

## Menjalankan

```powershell
python main.py
```

---

## Modul yang Tersedia

### 1. Windows Credential Manager

Mengelola credential Windows untuk akses file sharing (NAS, SMB share, dll).

| Fitur | Deskripsi |
|-------|-----------|
| **Tambah / Update** | Simpan credential baru atau timpa yang sudah ada |
| **Lihat Daftar** | Tampilkan semua credential dengan filter |
| **Hapus** | Hapus credential berdasarkan target |
| **Test Koneksi** | Verifikasi credential dengan koneksi ke share path |

#### Format Target yang Didukung

```
\\SERVER\ShareName        → UNC path (direkomendasikan)
\\192.168.1.10\Data       → UNC dengan IP
nas.company.local         → FQDN
192.168.1.50              → IP saja
```

#### Format Username yang Didukung

```
nasuser                   → local user
DOMAIN\username           → domain user
user@domain.com           → UPN format
```

---

## Struktur Project

```
add-credential/
├── main.py                       # Entry point
├── requirements.txt
├── README.md
├── modules/
│   └── credential_manager.py     # Modul Windows Credential Manager
└── utils/
    ├── console.py                # Rich terminal helpers & banner
    └── validator.py              # Input validation
```

---

## Cara Verifikasi Manual

Setelah menambah credential, verifikasi via:

```powershell
# Lihat semua credential
cmdkey /list

# Cek koneksi ke NAS
net use \\NAS-01\Data
```

Atau buka **Control Panel → Credential Manager → Windows Credentials**.

---

## Menambah Modul Baru

1. Buat file baru di `modules/nama_modul.py`
2. Import fungsi-fungsinya di `main.py`
3. Tambahkan entry di `MAIN_MENU` dan buat sub-menu handler
