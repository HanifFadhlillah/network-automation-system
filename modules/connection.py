"""
=============================================================
modules/connection.py - SSH Connection Module
Network Automation Configuration System
=============================================================
Modul ini menangani koneksi SSH ke perangkat jaringan
menggunakan library Netmiko dengan error handling lengkap.
=============================================================
"""

from netmiko import ConnectHandler
from netmiko.exceptions import (
    NetmikoTimeoutException,
    NetmikoAuthenticationException,
)
from typing import Optional, List, Dict
import socket

from modules.logger import AutomationLogger


class ConnectionError(Exception):
    """Exception kustom untuk error koneksi jaringan."""
    pass


class DeviceConnection:
    """
    Mengelola koneksi SSH ke satu perangkat jaringan.
    Menggunakan context manager untuk koneksi yang aman.
    """

    def __init__(self, device: Dict, logger: AutomationLogger):
        """
        Args:
            device (dict): Data perangkat dari inventory
            logger (AutomationLogger): Instance logger
        """
        self.device = device
        self.logger = logger
        self.name = device["name"]
        self.host = device["host"]
        self.connection = None
        self._connected = False

    def connect(self) -> bool:
        """
        Membuka koneksi SSH ke perangkat.

        Returns:
            bool: True jika berhasil, False jika gagal
        """
        self.logger.device_start(self.name, self.host)

        try:
            # Buat parameter koneksi dari data device
            conn_params = {
                "device_type": self.device["device_type"],
                "host":        self.device["host"],
                "username":    self.device["username"],
                "password":    self.device["password"],
                "port":        self.device.get("port", 22),
                "timeout":     self.device.get("timeout", 30),
                "secret":      self.device.get("secret", ""),
                "verbose":     False,
            }

            self.connection = ConnectHandler(**conn_params)

            # Masuk ke enable mode jika ada secret
            if self.device.get("secret"):
                self.connection.enable()

            self._connected = True
            self.logger.device_success(self.name, "Koneksi SSH")
            return True

        except NetmikoAuthenticationException:
            self.logger.device_error(
                self.name, "Koneksi SSH",
                "Autentikasi gagal - periksa username/password"
            )
            return False

        except NetmikoTimeoutException:
            self.logger.device_error(
                self.name, "Koneksi SSH",
                f"Timeout - perangkat tidak merespons dalam waktu yang ditentukan"
            )
            return False

        except socket.gaierror:
            self.logger.device_error(
                self.name, "Koneksi SSH",
                f"Host tidak dapat dijangkau: {self.host}"
            )
            return False

        except Exception as e:
            self.logger.device_error(self.name, "Koneksi SSH", str(e))
            return False

    def disconnect(self) -> None:
        """Menutup koneksi SSH dengan aman."""
        if self.connection and self._connected:
            try:
                self.connection.disconnect()
                self._connected = False
                self.logger.debug(f"[{self.name}] Koneksi ditutup")
            except Exception as e:
                self.logger.warning(
                    f"[{self.name}] Masalah saat menutup koneksi: {e}"
                )

    def is_connected(self) -> bool:
        """Mengecek apakah koneksi masih aktif."""
        return self._connected

    def send_command(self, command: str) -> Optional[str]:
        """
        Mengirim satu perintah ke perangkat.

        Args:
            command (str): Perintah yang akan dieksekusi

        Returns:
            str: Output dari perangkat, atau None jika gagal
        """
        if not self._connected:
            self.logger.error(f"[{self.name}] Belum terhubung ke perangkat")
            return None

        try:
            self.logger.debug(f"[{self.name}] Menjalankan: {command}")
            output = self.connection.send_command(command)
            return output
        except Exception as e:
            self.logger.device_error(self.name, f"Perintah '{command}'", str(e))
            return None

    def send_config_set(self, commands: List[str]) -> Optional[str]:
        """
        Mengirim sekumpulan perintah konfigurasi.

        Args:
            commands (list): Daftar perintah konfigurasi

        Returns:
            str: Output hasil konfigurasi, atau None jika gagal
        """
        if not self._connected:
            self.logger.error(f"[{self.name}] Belum terhubung ke perangkat")
            return None

        try:
            self.logger.debug(
                f"[{self.name}] Mengirim {len(commands)} perintah konfigurasi"
            )
            output = self.connection.send_config_set(commands)
            self.connection.save_config()  # Simpan ke NVRAM
            self.logger.debug(f"[{self.name}] Konfigurasi tersimpan ke NVRAM")
            return output
        except Exception as e:
            self.logger.device_error(self.name, "Push konfigurasi", str(e))
            return None

    def get_running_config(self) -> Optional[str]:
        """
        Mengambil running configuration dari perangkat.

        Returns:
            str: Isi running config, atau None jika gagal
        """
        return self.send_command("show running-config")

    # ─── Context Manager Support ──────────────────────────────

    def __enter__(self):
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.disconnect()
        return False  # Tidak suppress exception
