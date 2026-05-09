"""
=============================================================
modules/logger.py - Logging Module
Network Automation Configuration System
=============================================================
Modul ini menangani pencatatan seluruh aktivitas sistem ke
file log dan konsol secara terstruktur dan terjadwal.
=============================================================
"""

import logging
import os
from datetime import datetime
from typing import Optional


class AutomationLogger:
    """
    Logger khusus untuk sistem Network Automation.
    Mencatat aktivitas ke file log dan konsol secara bersamaan.
    """

    LOG_FORMAT = "[%(asctime)s] [%(levelname)-8s] [%(name)s] %(message)s"
    DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

    def __init__(self, log_dir: str = "logs", session_id: Optional[str] = None):
        """
        Inisialisasi logger.

        Args:
            log_dir (str): Direktori untuk menyimpan file log
            session_id (str): ID unik untuk sesi ini (opsional)
        """
        self.log_dir = log_dir
        self.session_id = session_id or datetime.now().strftime("%Y%m%d_%H%M%S")
        os.makedirs(log_dir, exist_ok=True)

        self._setup_logger()

    def _setup_logger(self) -> None:
        """Konfigurasi logger dengan handler file dan konsol."""
        self.logger = logging.getLogger(f"NetAuto_{self.session_id}")
        self.logger.setLevel(logging.DEBUG)

        # Hindari duplikasi handler
        if self.logger.handlers:
            self.logger.handlers.clear()

        formatter = logging.Formatter(self.LOG_FORMAT, datefmt=self.DATE_FORMAT)

        # === Handler 1: File Log (semua level) ===
        log_filename = os.path.join(
            self.log_dir, f"automation_{self.session_id}.log"
        )
        file_handler = logging.FileHandler(log_filename, encoding="utf-8")
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(formatter)

        # === Handler 2: Konsol (INFO ke atas) ===
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(formatter)

        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)

        self.log_file = log_filename

    # ─── Public Methods ────────────────────────────────────────

    def info(self, message: str) -> None:
        """Log informasi umum."""
        self.logger.info(message)

    def success(self, message: str) -> None:
        """Log aktivitas berhasil (menggunakan level INFO)."""
        self.logger.info(f"✓ {message}")

    def warning(self, message: str) -> None:
        """Log peringatan."""
        self.logger.warning(message)

    def error(self, message: str) -> None:
        """Log error."""
        self.logger.error(f"✗ {message}")

    def debug(self, message: str) -> None:
        """Log debug (hanya ke file)."""
        self.logger.debug(message)

    def section(self, title: str) -> None:
        """Log pemisah bagian untuk keterbacaan."""
        separator = "─" * 60
        self.logger.info(separator)
        self.logger.info(f"  {title.upper()}")
        self.logger.info(separator)

    def device_start(self, device_name: str, host: str) -> None:
        """Log awal pemrosesan perangkat."""
        self.logger.info(f"[{device_name}] Menghubungkan ke {host}...")

    def device_success(self, device_name: str, action: str) -> None:
        """Log keberhasilan aksi pada perangkat."""
        self.logger.info(f"[{device_name}] ✓ {action} berhasil")

    def device_error(self, device_name: str, action: str, error: str) -> None:
        """Log kegagalan aksi pada perangkat."""
        self.logger.error(f"[{device_name}] ✗ {action} gagal: {error}")

    def get_log_path(self) -> str:
        """Mengembalikan path file log saat ini."""
        return self.log_file
