"""
=============================================================
main.py - Main Entry Point
Network Automation Configuration System
=============================================================
Script utama yang mengintegrasikan semua modul dan menyediakan
antarmuka CLI untuk menjalankan otomatisasi jaringan.

Penggunaan:
    python main.py backup              → Backup semua perangkat
    python main.py backup --tag core   → Backup perangkat dengan tag tertentu
    python main.py push --cmd "ntp server 1.1.1.1"
    python main.py status              → Cek koneksi semua perangkat
    python main.py list-backups        → Tampilkan daftar backup
=============================================================
"""

import argparse
import sys
import os
from datetime import datetime

from modules.inventory import DeviceInventory
from modules.logger import AutomationLogger
from modules.backup import BackupManager
from modules.push_config import ConfigPusher
from modules.connection import DeviceConnection


# ─── Konfigurasi Path ────────────────────────────────────────
BASE_DIR      = os.path.dirname(os.path.abspath(__file__))
INVENTORY_FILE = os.path.join(BASE_DIR, "inventory.yaml")
BACKUP_DIR    = os.path.join(BASE_DIR, "backups")
CONFIG_DIR    = os.path.join(BASE_DIR, "configs")
LOG_DIR       = os.path.join(BASE_DIR, "logs")


def print_banner():
    """Tampilkan banner aplikasi."""
    banner = """
╔══════════════════════════════════════════════════════════════╗
║        Network Automation Configuration System               ║
║        Berbasis Python + Netmiko                             ║
║        Developed for Portfolio Project                       ║
╚══════════════════════════════════════════════════════════════╝
"""
    print(banner)


def print_results_table(results: list, columns: list):
    """Mencetak hasil dalam format tabel sederhana."""
    if not results:
        print("  (Tidak ada hasil)")
        return

    col_widths = {col: len(col) for col in columns}
    for row in results:
        for col in columns:
            col_widths[col] = max(col_widths[col], len(str(row.get(col, "-"))))

    header = "  " + " | ".join(col.upper().ljust(col_widths[col]) for col in columns)
    separator = "  " + "-+-".join("-" * col_widths[col] for col in columns)

    print(header)
    print(separator)
    for row in results:
        line = "  " + " | ".join(
            str(row.get(col, "-")).ljust(col_widths[col]) for col in columns
        )
        print(line)


# ─── Sub-command: backup ─────────────────────────────────────

def cmd_backup(args, inventory: DeviceInventory, logger: AutomationLogger):
    """Jalankan backup konfigurasi."""
    if args.tag:
        devices = inventory.get_devices_by_tag(args.tag)
        logger.info(f"Filter tag '{args.tag}': {len(devices)} perangkat ditemukan")
    elif args.name:
        device = inventory.get_device_by_name(args.name)
        devices = [device] if device else []
        if not devices:
            logger.error(f"Perangkat '{args.name}' tidak ditemukan di inventory")
            return
    else:
        devices = inventory.get_all_devices()

    if not devices:
        logger.warning("Tidak ada perangkat yang akan di-backup")
        return

    backup_mgr = BackupManager(BACKUP_DIR, logger)
    results = backup_mgr.backup_all(devices)

    print("\n  HASIL BACKUP:")
    print_results_table(
        results, ["device", "host", "status", "file", "size"]
    )


# ─── Sub-command: push ────────────────────────────────────────

def cmd_push(args, inventory: DeviceInventory, logger: AutomationLogger):
    """Push konfigurasi ke perangkat."""
    pusher = ConfigPusher(CONFIG_DIR, logger)

    if args.tag:
        devices = inventory.get_devices_by_tag(args.tag)
    elif args.name:
        device = inventory.get_device_by_name(args.name)
        devices = [device] if device else []
    else:
        devices = inventory.get_all_devices()

    if not devices:
        logger.error("Tidak ada perangkat yang cocok")
        return

    if args.template:
        results = pusher.push_from_template(devices, args.template)
    elif args.cmd:
        commands = [c.strip() for c in args.cmd.split(";")]
        results = pusher.push_to_all(devices, commands)
    else:
        logger.error("Gunakan --cmd atau --template untuk push konfigurasi")
        return

    report_path = pusher.save_report(results)
    print(f"\n  Laporan tersimpan: {report_path}")
    print("\n  HASIL PUSH:")
    print_results_table(results, ["device", "host", "status", "error"])


# ─── Sub-command: status ─────────────────────────────────────

def cmd_status(args, inventory: DeviceInventory, logger: AutomationLogger):
    """Cek status koneksi semua perangkat."""
    logger.section("Pengecekan Status Perangkat")
    devices = inventory.get_all_devices()
    results = []

    for device in devices:
        conn = DeviceConnection(device, logger)
        ok = conn.connect()
        conn.disconnect()

        results.append({
            "device":   device["name"],
            "host":     device["host"],
            "role":     device.get("role", "-"),
            "location": device.get("location", "-"),
            "status":   "✓ Online" if ok else "✗ Offline",
        })

    print("\n  STATUS PERANGKAT:")
    print_results_table(results, ["device", "host", "role", "status"])


# ─── Sub-command: list-backups ────────────────────────────────

def cmd_list_backups(args, inventory: DeviceInventory, logger: AutomationLogger):
    """Tampilkan daftar backup yang tersedia."""
    backup_mgr = BackupManager(BACKUP_DIR, logger)
    backups = backup_mgr.list_backups(device_name=args.name if hasattr(args, "name") else None)

    if not backups:
        print("  Belum ada file backup.")
        return

    print(f"\n  DAFTAR BACKUP ({len(backups)} file):")
    print_results_table(backups, ["date", "file", "size", "modified"])


# ─── Main ─────────────────────────────────────────────────────

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Network Automation Configuration System",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Contoh Penggunaan:
  python main.py backup                       # Backup semua perangkat
  python main.py backup --tag core            # Backup perangkat core saja
  python main.py backup --name R1-Core        # Backup satu perangkat
  python main.py push --cmd "ntp server 1.1.1.1; logging 10.0.0.1"
  python main.py push --template ntp.txt --tag production
  python main.py status                       # Cek status semua perangkat
  python main.py list-backups                 # Lihat daftar backup
        """
    )

    subparsers = parser.add_subparsers(dest="command", help="Perintah yang tersedia")

    # backup
    p_backup = subparsers.add_parser("backup", help="Backup running-config perangkat")
    p_backup.add_argument("--tag",  help="Filter perangkat berdasarkan tag")
    p_backup.add_argument("--name", help="Nama spesifik perangkat")

    # push
    p_push = subparsers.add_parser("push", help="Push konfigurasi ke perangkat")
    p_push.add_argument("--cmd",      help="Perintah CLI (pisahkan dengan ;)")
    p_push.add_argument("--template", help="Nama file template di folder configs/")
    p_push.add_argument("--tag",      help="Filter perangkat berdasarkan tag")
    p_push.add_argument("--name",     help="Nama spesifik perangkat")

    # status
    subparsers.add_parser("status", help="Cek koneksi semua perangkat")

    # list-backups
    p_lb = subparsers.add_parser("list-backups", help="Tampilkan daftar file backup")
    p_lb.add_argument("--name", help="Filter berdasarkan nama perangkat")

    return parser


def main():
    print_banner()

    parser = build_parser()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(0)

    # Inisialisasi logger dan inventory
    logger = AutomationLogger(log_dir=LOG_DIR)
    logger.info(f"Sesi dimulai | Command: {args.command}")

    try:
        inventory = DeviceInventory(INVENTORY_FILE)
        summary = inventory.summary()
        logger.info(
            f"Inventory dimuat: {summary['total_devices']} perangkat dari {INVENTORY_FILE}"
        )
    except Exception as e:
        logger.error(f"Gagal memuat inventory: {e}")
        sys.exit(1)

    # Dispatch ke sub-command
    COMMANDS = {
        "backup":       cmd_backup,
        "push":         cmd_push,
        "status":       cmd_status,
        "list-backups": cmd_list_backups,
    }

    handler = COMMANDS.get(args.command)
    if handler:
        handler(args, inventory, logger)
    else:
        parser.print_help()

    logger.info(f"Sesi selesai | Log: {logger.get_log_path()}")
    print(f"\n  Log tersimpan: {logger.get_log_path()}\n")


if __name__ == "__main__":
    main()
