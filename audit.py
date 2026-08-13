`   12wQ    QAZWimport datetime
import os
import platform
import socket
import subprocess

import psutil
import wmi


def get_system_info():
    """Mengumpulkan informasi dasar, OS, hardware, dan BIOS."""
    try:
        c = wmi.WMI()
        system_info = c.Win32_ComputerSystem()[0]
        bios_info = c.Win32_BIOS()[0]
        processor_info = c.Win32_Processor()[0]
        processor_name = processor_info.Name.strip()
        total_ram_gb = round(float(psutil.virtual_memory().total) / (1024**3), 2)
        info = [
            "--------------------------------------------------------------------------------",
            "[ INFORMASI DASAR & SISTEM OPERASI ]",
            "--------------------------------------------------------------------------------",
            f"Nama Komputer         : {socket.gethostname()}",
            f"Sistem Operasi        : {platform.system()} {platform.release()} ({platform.version()})",
            f"Arsitektur            : {platform.machine()}",
            "\n--------------------------------------------------------------------------------",
            "[ SPESIFIKASI HARDWARE ]",
            "--------------------------------------------------------------------------------",
            f"Pabrikan              : {system_info.Manufacturer}",
            f"Model                 : {system_info.Model}",
            f"Prosesor              : {processor_name}",
            f"Total RAM             : {total_ram_gb} GB",
            f"Versi BIOS            : {bios_info.SMBIOSBIOSVersion}",
        ]
        return "\n".join(info)
    except Exception as e:
        return f"[ERROR] Gagal mendapatkan informasi sistem: {e}"


def get_windows_update_info():
    """Mengambil informasi update Windows terakhir yang terinstall dengan penanganan format tanggal."""
    try:
        info = [
            "\n--------------------------------------------------------------------------------",
            "[ INFORMASI WINDOWS UPDATE ]",
            "--------------------------------------------------------------------------------",
        ]
        c = wmi.WMI()
        updates = c.Win32_QuickFixEngineering()
        if not updates:
            info.append("Tidak ada data update (hotfix) yang ditemukan.")
            return "\n".join(info)
        sorted_updates = sorted(updates, key=lambda u: u.InstalledOn, reverse=True)
        latest_update = sorted_updates[0]
        date_str = latest_update.InstalledOn
        formatted_date = ""
        try:
            formatted_date = datetime.datetime.strptime(date_str, "%Y%m%d").strftime(
                "%Y-%m-%d"
            )
        except ValueError:
            formatted_date = date_str
        info.append(f"Update Terakhir         : {latest_update.HotFixID}")
        info.append(f"Deskripsi               : {latest_update.Description}")
        info.append(f"Tanggal Install         : {formatted_date}")
        return "\n".join(info)
    except Exception as e:
        return f"[ERROR] Gagal mendapatkan informasi Windows Update: {e}"


def get_user_accounts_info():
    """Mengambil daftar semua akun pengguna lokal di PC."""
    try:
        info = [
            "\n--------------------------------------------------------------------------------",
            "[ DAFTAR AKUN PENGGUNA LOKAL ]",
            "--------------------------------------------------------------------------------",
            f"{'Nama User':<30}{'Nama Lengkap':<30}{'Status'}",
        ]
        c = wmi.WMI()
        for user in c.Win32_UserAccount(LocalAccount=True):
            status = "Tidak Aktif" if user.Disabled else "Aktif"
            full_name = user.FullName if user.FullName else ""
            info.append(f"{user.Name:<30}{full_name:<30}{status}")
        return "\n".join(info)
    except Exception as e:
        return f"[ERROR] Gagal mendapatkan daftar pengguna: {e}"


def get_network_info():
    """Mengumpulkan informasi detail jaringan menggunakan ipconfig."""
    try:
        result = subprocess.run(
            ["ipconfig", "/all"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="ignore",
        )
        lines = result.stdout.split("\n")
        relevant_lines = [
            line
            for line in lines
            if "Host Name" in line
            or "Physical Address" in line
            or "IPv4 Address" in line
            or "Default Gateway" in line
            or "DNS Servers" in line
        ]
        info = [
            "\n--------------------------------------------------------------------------------",
            "[ INFORMASI JARINGAN (NETWORK) ]",
            "--------------------------------------------------------------------------------",
            "\n".join(relevant_lines),
        ]
        return "\n".join(info)
    except Exception as e:
        return f"[ERROR] Gagal mendapatkan informasi jaringan: {e}"


def get_gpu_info():
    """Mengumpulkan informasi kartu grafis (VGA)."""
    try:
        c = wmi.WMI()
        gpu_info = [gpu.Name for gpu in c.Win32_VideoController()]
        info = [
            "\n--------------------------------------------------------------------------------",
            "[ INFORMASI KARTU GRAFIS (VGA) ]",
            "--------------------------------------------------------------------------------",
        ]
        info.extend(gpu_info)
        return "\n".join(info)
    except Exception as e:
        return f"[ERROR] Gagal mendapatkan informasi GPU: {e}"


def get_disk_info():
    """Mengumpulkan informasi penyimpanan (disk drive) dengan penanganan error."""
    try:
        info = [
            "\n--------------------------------------------------------------------------------",
            "[ INFORMASI PENYIMPANAN (DISK DRIVE) ]",
            "--------------------------------------------------------------------------------",
            f"{'Drive':<10}{'Volume Name':<20}{'Total (GB)':<15}{'Free (GB)':<15}{'Used (%)':<10}",
        ]
        partitions = psutil.disk_partitions()
        for p in partitions:
            try:
                usage = psutil.disk_usage(p.mountpoint)
                total_gb = round(usage.total / (1024**3), 2)
                free_gb = round(usage.free / (1024**3), 2)
                volume_name = "N/A"
                try:
                    vol_output = subprocess.check_output(
                        f"vol {p.device.strip()}",
                        shell=True,
                        text=True,
                        stderr=subprocess.DEVNULL,
                        encoding="utf-8",
                        errors="ignore",
                    )
                    lines = vol_output.strip().split("\n")
                    if " in drive " in lines[0]:
                        volume_name = (
                            lines[0].split(" is ")[-1].strip()
                            if " is " in lines[0]
                            else "N/A"
                        )
                except (subprocess.CalledProcessError, IndexError):
                    volume_name = "Not Ready / N/A"
                if not volume_name:
                    volume_name = "N/A"
                info.append(
                    f"{p.device:<10}{volume_name:<20}{total_gb:<15}{free_gb:<15}{usage.percent:<10}"
                )
            except (PermissionError, FileNotFoundError):
                continue
        return "\n".join(info)
    except Exception as e:
        return f"[ERROR] Gagal mendapatkan informasi disk: {e}"


def get_installed_apps():
    """Mengumpulkan daftar aplikasi terinstall menggunakan library WMI secara langsung."""
    try:
        info = [
            "\n--------------------------------------------------------------------------------",
            "[ DAFTAR APLIKASI TERINSTALL (PROGRAMS) ]",
            "--------------------------------------------------------------------------------",
            "Harap tunggu, proses ini bisa memakan waktu beberapa menit...",
            f"\n{'Nama Aplikasi':<70} {'Versi':<25} {'Tanggal Install'}",
        ]

        c = wmi.WMI()
        # Mengambil data aplikasi secara langsung sebagai objek, bukan teks
        for product in c.Win32_Product():
            name = product.Name if product.Name else "N/A"
            version = product.Version if product.Version else "N/A"
            installdate_str = product.InstallDate

            formatted_date = "N/A"
            if installdate_str:
                try:
                    # Mengubah format YYYYMMDD menjadi YYYY-MM-DD
                    formatted_date = datetime.datetime.strptime(
                        installdate_str, "%Y%m%d"
                    ).strftime("%Y-%m-%d")
                except (ValueError, TypeError):
                    # Jika format tanggal tidak sesuai, tampilkan apa adanya
                    formatted_date = installdate_str

            # Menggunakan f-string untuk format kolom yang rapi dan pasti
            info.append(f"{name:<70} {version:<25} {formatted_date}")

        return "\n".join(info)
    except Exception as e:
        return f"[ERROR] Gagal mendapatkan daftar aplikasi: {e}"


def main():
    """Fungsi utama untuk menjalankan semua koleksi data dan menyimpan ke file."""
    print("Memulai proses audit spesifikasi PC...")
    hostname = socket.gethostname()
    output_filename = f"{hostname}_specs.txt"
    try:
        with open(output_filename, "w", encoding="utf-8") as f:
            f.write(
                "================================================================================\n"
            )
            f.write("                       LAPORAN AUDIT SPESIFIKASI KOMPUTER\n")
            f.write(
                "================================================================================\n"
            )
            f.write(
                f"Laporan dibuat pada   : {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
            )
            f.write(f"User Aktif saat Audit : {os.getlogin()}\n")
            f.write(get_system_info() + "\n")
            f.write(get_windows_update_info() + "\n")
            f.write(get_user_accounts_info() + "\n")
            f.write(get_network_info() + "\n")
            f.write(get_gpu_info() + "\n")
            f.write(get_disk_info() + "\n")
            f.write(get_installed_apps() + "\n")
            f.write(
                "\n================================================================================\n"
            )
            f.write("                             AKHIR DARI LAPORAN\n")
            f.write(
                "================================================================================\n"
            )
        print(f"\n[SUKSES] Laporan berhasil dibuat!")
        print(f"File disimpan sebagai: {os.path.abspath(output_filename)}")
    except Exception as e:
        print(f"\n[GAGAL] Terjadi error fatal: {e}")
        with open("audit_error.log", "w") as log_file:
            log_file.write(f"Error pada {datetime.datetime.now()}: {e}")
    print("\nProses selesai. Tekan Enter untuk keluar.")
    input()


if __name__ == "__main__":
    main()
