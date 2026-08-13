"""
main.py
IT Ops CLI Tools — Entry Point
Interactive main menu untuk modul-modul IT Ops.
Author: manusi4hiu
"""

import sys
import os

# ---------------------------------------------------------------------------
# Ensure project root is in sys.path (works from any CWD)
# ---------------------------------------------------------------------------
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from rich.console import Console

from utils.console import (
    console, print_banner, section, print_menu, ask, confirm, muted, error, info
)
from modules.credential_manager import (
    add_credential,
    list_credentials,
    delete_credential,
    test_connection,
)

# ---------------------------------------------------------------------------
# Module registry — tambah modul baru di sini
# ---------------------------------------------------------------------------

MAIN_MENU: list[tuple[str, str]] = [
    ("1", "Windows Credential Manager"),
    ("0", "Keluar"),
]

CREDENTIAL_MENU: list[tuple[str, str]] = [
    ("1", "Tambah / Update Credential"),
    ("2", "Lihat Daftar Credential"),
    ("3", "Hapus Credential"),
    ("4", "Test Koneksi ke File Share"),
    ("0", "Kembali ke Menu Utama"),
]


# ---------------------------------------------------------------------------
# Sub-menu: Credential Manager
# ---------------------------------------------------------------------------

def menu_credential_manager() -> None:
    while True:
        print_menu("Windows Credential Manager", CREDENTIAL_MENU)
        choice = ask("Pilih menu").strip()

        if choice == "1":
            add_credential()
        elif choice == "2":
            list_credentials()
        elif choice == "3":
            delete_credential()
        elif choice == "4":
            test_connection()
        elif choice == "0":
            break
        else:
            error(f"Pilihan '{choice}' tidak valid.")

        console.print()
        input("  Tekan Enter untuk melanjutkan...")
        console.clear()
        print_banner()


# ---------------------------------------------------------------------------
# Main loop
# ---------------------------------------------------------------------------

def main() -> None:
    console.clear()
    print_banner()

    while True:
        print_menu("Menu Utama — IT Ops Tools", MAIN_MENU)
        choice = ask("Pilih menu").strip()

        if choice == "1":
            console.clear()
            print_banner()
            menu_credential_manager()
            console.clear()
            print_banner()

        elif choice == "0":
            console.print()
            if confirm("Yakin ingin keluar?", default=True):
                muted("Sampai jumpa! — manusi4hiu")
                console.print()
                sys.exit(0)
        else:
            error(f"Pilihan '{choice}' tidak valid.")

        console.print()


# ---------------------------------------------------------------------------
# Guard
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        console.print()
        muted("\n  Program dihentikan (Ctrl+C). Sampai jumpa!")
        sys.exit(0)
