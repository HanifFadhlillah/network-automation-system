"""
=============================================================
modules/inventory.py - Inventory Management Module
Network Automation Configuration System
=============================================================
Modul ini bertanggung jawab untuk membaca dan memvalidasi
data perangkat dari file inventory (YAML/JSON).
=============================================================
"""

import yaml
import json
import os
from typing import List, Dict, Optional


class DeviceInventory:
    """
    Kelas untuk mengelola inventory perangkat jaringan.
    Mendukung format file YAML dan JSON.
    """

    REQUIRED_FIELDS = ["name", "host", "device_type", "username", "password"]

    def __init__(self, inventory_file: str):
        """
        Inisialisasi InventoryManager dengan path file inventory.

        Args:
            inventory_file (str): Path ke file inventory (YAML/JSON)
        """
        self.inventory_file = inventory_file
        self.devices: List[Dict] = []
        self._load_inventory()

    def _load_inventory(self) -> None:
        """Membaca dan memparse file inventory."""
        if not os.path.exists(self.inventory_file):
            raise FileNotFoundError(
                f"File inventory tidak ditemukan: {self.inventory_file}"
            )

        _, ext = os.path.splitext(self.inventory_file)
        ext = ext.lower()

        with open(self.inventory_file, "r") as f:
            if ext in [".yaml", ".yml"]:
                data = yaml.safe_load(f)
            elif ext == ".json":
                data = json.load(f)
            else:
                raise ValueError(f"Format file tidak didukung: {ext}")

        self.devices = data.get("devices", [])
        self._validate_inventory()

    def _validate_inventory(self) -> None:
        """Validasi setiap device memiliki field yang diperlukan."""
        errors = []
        for i, device in enumerate(self.devices):
            missing = [f for f in self.REQUIRED_FIELDS if f not in device]
            if missing:
                errors.append(
                    f"Device #{i+1} ({device.get('name', 'Unknown')}): "
                    f"Field wajib tidak ada: {', '.join(missing)}"
                )

        if errors:
            raise ValueError("Inventory tidak valid:\n" + "\n".join(errors))

    def get_all_devices(self) -> List[Dict]:
        """Mengembalikan semua perangkat dalam inventory."""
        return self.devices

    def get_device_by_name(self, name: str) -> Optional[Dict]:
        """Mencari perangkat berdasarkan nama."""
        for device in self.devices:
            if device["name"].lower() == name.lower():
                return device
        return None

    def get_devices_by_tag(self, tag: str) -> List[Dict]:
        """Mengembalikan perangkat yang memiliki tag tertentu."""
        result = []
        for device in self.devices:
            tags = device.get("tags", [])
            if tag.lower() in [t.lower() for t in tags]:
                result.append(device)
        return result

    def get_devices_by_role(self, role: str) -> List[Dict]:
        """Mengembalikan perangkat berdasarkan role."""
        return [
            d for d in self.devices
            if d.get("role", "").lower() == role.lower()
        ]

    def summary(self) -> Dict:
        """Mengembalikan ringkasan inventory."""
        roles = {}
        for device in self.devices:
            role = device.get("role", "unknown")
            roles[role] = roles.get(role, 0) + 1

        return {
            "total_devices": len(self.devices),
            "roles": roles,
            "file": self.inventory_file,
        }
