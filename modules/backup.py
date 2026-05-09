"""
=============================================================
modules/backup.py - Backup Configuration Module
Network Automation Configuration System
=============================================================
Modul ini menangani pengambilan dan penyimpanan konfigurasi
running-config dari perangkat jaringan secara otomatis.
=============================================================
"""

import os
from datetime import datetime
from typing import Dict, Optional, List

from modules.connection import DeviceConnection
from modules.logger import AutomationLogger


class BackupManager:
    """
    Mengelola proses backup konfigurasi perangkat jaringan.
    Menyimpan file backup secara terstruktur per tanggal.
    """

    def __init__(self, backup_dir: str, logger: AutomationLogger):
        """
        Args:
            backup_dir (str): Direktori root untuk menyimpan backup
            logger (AutomationLogger): Instance logger
        """
        self.backup_dir = backup_dir
        self.logger = logger
        os.makedirs(backup_dir, exist_ok=True)

    def _get_backup_path(self, device_name: str) -> str:
        """
        Membuat path file backup berdasarkan nama device dan tanggal.
        Format: backups/YYYY-MM-DD/device_name_HHMMSS.txt
        """
        today = datetime.now().strftime("%Y-%m-%d")
        timestamp = datetime.now().strftime("%H%M%S")
        daily_dir = os.path.join(self.backup_dir, today)
        os.makedirs(daily_dir, exist_ok=True)

        filename = f"{device_name}_{timestamp}.txt"
        return os.path.join(daily_dir, filename)

    def backup_device(self, device: Dict) -> Dict:
        """
        Melakukan backup konfigurasi satu perangkat.

        Args:
            device (dict): Data perangkat dari inventory

        Returns:
            dict: Hasil backup dengan status dan detail
        """
        name = device["name"]
        result = {
            "device": name,
            "host":   device["host"],
            "status": "failed",
            "file":   None,
            "size":   0,
            "error":  None,
        }

        with DeviceConnection(device, self.logger) as conn:
            if not conn.is_connected():
                result["error"] = "Gagal terhubung ke perangkat"
                self.logger.device_error(name, "Backup", result["error"])
                return result

            # Ambil running-config
            config = conn.get_running_config()

            if config is None or len(config.strip()) == 0:
                result["error"] = "Running-config kosong atau tidak dapat diambil"
                self.logger.device_error(name, "Backup", result["error"])
                return result

            # Simpan ke file
            backup_path = self._get_backup_path(name)
            header = self._build_backup_header(device)

            with open(backup_path, "w", encoding="utf-8") as f:
                f.write(header)
                f.write(config)
                f.write("\n\n! === END OF BACKUP ===\n")

            result["status"] = "success"
            result["file"]   = backup_path
            result["size"]   = os.path.getsize(backup_path)

            self.logger.device_success(
                name, f"Backup disimpan → {backup_path} ({result['size']} bytes)"
            )

        return result

    def backup_all(self, devices: List[Dict]) -> List[Dict]:
        """
        Melakukan backup ke semua perangkat dalam daftar.

        Args:
            devices (list): Daftar perangkat

        Returns:
            list: Daftar hasil backup setiap perangkat
        """
        self.logger.section(f"Backup Konfigurasi ({len(devices)} Perangkat)")
        results = []

        for i, device in enumerate(devices, 1):
            self.logger.info(f"[{i}/{len(devices)}] Memproses {device['name']}...")
            result = self.backup_device(device)
            results.append(result)

        # Ringkasan
        success = sum(1 for r in results if r["status"] == "success")
        failed  = len(results) - success
        self.logger.info(
            f"Backup selesai: {success} berhasil, {failed} gagal dari {len(results)} perangkat"
        )

        return results

    def _build_backup_header(self, device: Dict) -> str:
        """Membuat header informatif untuk file backup."""
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        return (
            f"! ============================================================\n"
            f"! BACKUP KONFIGURASI - Network Automation System\n"
            f"! ============================================================\n"
            f"! Perangkat  : {device['name']}\n"
            f"! Host       : {device['host']}\n"
            f"! Lokasi     : {device.get('location', '-')}\n"
            f"! Role       : {device.get('role', '-')}\n"
            f"! Waktu      : {now}\n"
            f"! ============================================================\n\n"
        )

    def list_backups(self, device_name: Optional[str] = None) -> List[Dict]:
        """
        Menampilkan daftar file backup yang tersedia.

        Args:
            device_name (str): Filter berdasarkan nama perangkat (opsional)

        Returns:
            list: Daftar informasi file backup
        """
        backups = []
        for date_dir in sorted(os.listdir(self.backup_dir), reverse=True):
            date_path = os.path.join(self.backup_dir, date_dir)
            if not os.path.isdir(date_path):
                continue
            for filename in sorted(os.listdir(date_path)):
                if not filename.endswith(".txt"):
                    continue
                if device_name and not filename.lower().startswith(device_name.lower()):
                    continue
                filepath = os.path.join(date_path, filename)
                backups.append({
                    "date":     date_dir,
                    "file":     filename,
                    "path":     filepath,
                    "size":     os.path.getsize(filepath),
                    "modified": datetime.fromtimestamp(
                        os.path.getmtime(filepath)
                    ).strftime("%Y-%m-%d %H:%M:%S"),
                })
        return backups
