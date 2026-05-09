"""
=============================================================
modules/push_config.py - Push Configuration Module
Network Automation Configuration System
=============================================================
Modul ini menangani pengiriman konfigurasi massal ke banyak
perangkat jaringan sekaligus dalam satu eksekusi.
=============================================================
"""

import os
import yaml
import json
from datetime import datetime
from typing import Dict, List, Optional

from modules.connection import DeviceConnection
from modules.logger import AutomationLogger


class ConfigPusher:
    """
    Mengelola proses pengiriman konfigurasi ke perangkat jaringan.
    Mendukung template konfigurasi dan push massal.
    """

    def __init__(self, config_dir: str, logger: AutomationLogger):
        """
        Args:
            config_dir (str): Direktori untuk template konfigurasi
            logger (AutomationLogger): Instance logger
        """
        self.config_dir = config_dir
        self.logger = logger
        os.makedirs(config_dir, exist_ok=True)

    def push_commands(self, device: Dict, commands: List[str]) -> Dict:
        """
        Mengirim daftar perintah konfigurasi ke satu perangkat.

        Args:
            device (dict): Data perangkat dari inventory
            commands (list): Daftar perintah CLI

        Returns:
            dict: Hasil eksekusi
        """
        name = device["name"]
        result = {
            "device":   name,
            "host":     device["host"],
            "status":   "failed",
            "commands": commands,
            "output":   None,
            "error":    None,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }

        with DeviceConnection(device, self.logger) as conn:
            if not conn.is_connected():
                result["error"] = "Gagal terhubung ke perangkat"
                return result

            output = conn.send_config_set(commands)

            if output is not None:
                result["status"] = "success"
                result["output"] = output
                self.logger.device_success(
                    name, f"Push konfigurasi ({len(commands)} perintah)"
                )
            else:
                result["error"] = "Gagal mengirim konfigurasi"
                self.logger.device_error(name, "Push konfigurasi", result["error"])

        return result

    def push_to_all(self, devices: List[Dict], commands: List[str]) -> List[Dict]:
        """
        Mengirim konfigurasi yang sama ke semua perangkat.

        Args:
            devices (list): Daftar perangkat tujuan
            commands (list): Perintah yang akan dikirim

        Returns:
            list: Daftar hasil push per perangkat
        """
        self.logger.section(
            f"Push Konfigurasi Massal ({len(devices)} Perangkat)"
        )
        self.logger.info(f"Perintah yang akan dikirim ({len(commands)} baris):")
        for cmd in commands:
            self.logger.debug(f"  > {cmd}")

        results = []
        for i, device in enumerate(devices, 1):
            self.logger.info(
                f"[{i}/{len(devices)}] Mengirim ke {device['name']}..."
            )
            result = self.push_commands(device, commands)
            results.append(result)

        success = sum(1 for r in results if r["status"] == "success")
        failed  = len(results) - success
        self.logger.info(
            f"Push selesai: {success} berhasil, {failed} gagal"
        )
        return results

    def push_from_template(
        self, devices: List[Dict], template_file: str, variables: Optional[Dict] = None
    ) -> List[Dict]:
        """
        Mengirim konfigurasi dari file template.

        Args:
            devices (list): Daftar perangkat tujuan
            template_file (str): Path ke file template perintah
            variables (dict): Variabel untuk substitusi di template (opsional)

        Returns:
            list: Daftar hasil push
        """
        template_path = os.path.join(self.config_dir, template_file)

        if not os.path.exists(template_path):
            self.logger.error(f"Template tidak ditemukan: {template_path}")
            return []

        with open(template_path, "r") as f:
            content = f.read()

        # Substitusi variabel jika ada
        if variables:
            for key, value in variables.items():
                content = content.replace(f"{{{key}}}", str(value))

        commands = [
            line.strip()
            for line in content.splitlines()
            if line.strip() and not line.strip().startswith("!")
        ]

        self.logger.info(
            f"Template '{template_file}' dimuat: {len(commands)} perintah"
        )
        return self.push_to_all(devices, commands)

    def save_report(self, results: List[Dict], output_dir: str = "logs") -> str:
        """
        Menyimpan laporan hasil push konfigurasi ke file JSON.

        Args:
            results (list): Daftar hasil push
            output_dir (str): Direktori output laporan

        Returns:
            str: Path file laporan
        """
        os.makedirs(output_dir, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_path = os.path.join(output_dir, f"push_report_{timestamp}.json")

        report = {
            "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "total":   len(results),
            "success": sum(1 for r in results if r["status"] == "success"),
            "failed":  sum(1 for r in results if r["status"] == "failed"),
            "results": results,
        }

        with open(report_path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2, ensure_ascii=False)

        self.logger.info(f"Laporan push disimpan → {report_path}")
        return report_path
