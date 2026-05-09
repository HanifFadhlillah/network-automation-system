"""
=============================================================
demo.py - Demo Script (Simulasi Tanpa Perangkat Nyata)
Network Automation Configuration System
=============================================================
Script ini mendemonstrasikan cara kerja sistem dengan
mensimulasikan koneksi dan output tanpa perangkat fisik.
Berguna untuk presentasi dan pengujian lokal.
=============================================================
"""

import os
import json
import time
import random
from datetime import datetime


# ─── Simulasi Output ─────────────────────────────────────────

SIMULATED_CONFIGS = {
    "R1-Core": """
Building configuration...

Current configuration : 1823 bytes
!
version 15.6
service timestamps debug datetime msec
service timestamps log datetime msec
!
hostname R1-Core
!
enable secret 5 $1$mERr$9cMnWDEPOkYmGBqZWX8p0.
!
interface GigabitEthernet0/0
 ip address 192.168.1.1 255.255.255.0
 no shutdown
!
interface GigabitEthernet0/1
 ip address 10.0.0.1 255.255.255.252
 no shutdown
!
router ospf 1
 router-id 1.1.1.1
 network 192.168.1.0 0.0.0.255 area 0
 network 10.0.0.0 0.0.0.3 area 0
!
ntp server 1.1.1.1
ntp server 8.8.8.8
!
line con 0
line vty 0 4
 transport input ssh
 login local
!
end
""",
    "SW1-Access": """
Building configuration...

Current configuration : 1205 bytes
!
version 15.0
hostname SW1-Access
!
spanning-tree mode rapid-pvst
!
vlan 10
 name DATA
vlan 20
 name VOICE
vlan 99
 name MANAGEMENT
!
interface GigabitEthernet0/1
 switchport mode access
 switchport access vlan 10
!
interface Vlan99
 ip address 192.168.1.10 255.255.255.0
!
end
""",
}


def simulate_delay(min_s=0.5, max_s=2.0):
    """Simulasi latensi jaringan."""
    time.sleep(random.uniform(min_s, max_s))


def demo_banner():
    print("""
╔══════════════════════════════════════════════════════════════╗
║        Network Automation Configuration System               ║
║        DEMO MODE (Simulasi - Tidak Perlu Perangkat Nyata)    ║
╚══════════════════════════════════════════════════════════════╝
""")


def demo_backup():
    """Simulasi proses backup konfigurasi."""
    print("\n" + "="*62)
    print("  DEMO: Backup Konfigurasi Multi-Device")
    print("="*62)

    devices = [
        {"name": "R1-Core",         "host": "192.168.1.1",  "role": "core-router"},
        {"name": "R2-Distribution", "host": "192.168.1.2",  "role": "dist-router"},
        {"name": "SW1-Access",      "host": "192.168.1.10", "role": "access-switch"},
        {"name": "SW2-Access",      "host": "192.168.1.11", "role": "access-switch"},
        {"name": "R3-Branch",       "host": "10.0.0.1",     "role": "branch-router"},
    ]

    # Simulasi R3-Branch offline untuk demo error handling
    offline = {"R3-Branch"}

    os.makedirs("backups/demo", exist_ok=True)
    results = []

    for i, dev in enumerate(devices, 1):
        print(f"\n  [{i}/{len(devices)}] {dev['name']} ({dev['host']})")
        print(f"  {'─'*50}")

        print("  → Membuka koneksi SSH...", end=" ", flush=True)
        simulate_delay(0.3, 0.8)

        if dev["name"] in offline:
            print("GAGAL")
            print("  ✗ Error: NetmikoTimeoutException - Perangkat tidak merespons")
            results.append({**dev, "status": "failed", "error": "Timeout"})
            continue

        print("OK")
        print("  → Autentikasi...", end=" ", flush=True)
        simulate_delay(0.2, 0.5)
        print("OK")

        print("  → Mengambil running-config...", end=" ", flush=True)
        simulate_delay(0.5, 1.5)
        print("OK")

        config = SIMULATED_CONFIGS.get(dev["name"], "! Simulated config\nhostname " + dev["name"])
        backup_path = f"backups/demo/{dev['name']}_{datetime.now().strftime('%H%M%S')}.txt"

        with open(backup_path, "w") as f:
            f.write(f"! Backup: {dev['name']} | {datetime.now()}\n")
            f.write(config)

        size = os.path.getsize(backup_path)
        print(f"  ✓ Tersimpan: {backup_path} ({size} bytes)")
        results.append({**dev, "status": "success", "file": backup_path, "size": size})

    print("\n" + "─"*62)
    print("  RINGKASAN BACKUP:")
    success = sum(1 for r in results if r["status"] == "success")
    print(f"  ✓ Berhasil : {success}/{len(devices)} perangkat")
    print(f"  ✗ Gagal    : {len(devices)-success}/{len(devices)} perangkat")
    return results


def demo_push():
    """Simulasi push konfigurasi massal."""
    print("\n" + "="*62)
    print("  DEMO: Push Konfigurasi Massal (NTP + Syslog)")
    print("="*62)

    commands = [
        "ntp server 1.1.1.1",
        "ntp server 8.8.8.8",
        "clock timezone WIB 7",
        "logging on",
        "logging buffered 10000",
        "logging 10.0.0.100",
    ]

    print(f"\n  Perintah yang akan dikirim ({len(commands)} baris):")
    for cmd in commands:
        print(f"    > {cmd}")

    devices = ["R1-Core", "R2-Distribution", "SW1-Access", "SW2-Access"]

    print()
    results = []
    for i, name in enumerate(devices, 1):
        print(f"  [{i}/{len(devices)}] Mengirim ke {name}...", end=" ", flush=True)
        simulate_delay(0.5, 1.2)
        print("✓ Berhasil")
        results.append({"device": name, "status": "success"})

    print("\n  ✓ Push konfigurasi selesai ke semua perangkat")
    return results


def demo_logging():
    """Tampilkan contoh log aktivitas."""
    print("\n" + "="*62)
    print("  DEMO: Log Aktivitas Sistem")
    print("="*62)

    sample_logs = [
        "[2025-01-15 09:00:01] [INFO    ] Sesi dimulai | Command: backup",
        "[2025-01-15 09:00:01] [INFO    ] Inventory dimuat: 5 perangkat",
        "[2025-01-15 09:00:02] [INFO    ] ──────────────────────────────",
        "[2025-01-15 09:00:02] [INFO    ]   BACKUP KONFIGURASI (5 Perangkat)",
        "[2025-01-15 09:00:02] [INFO    ] [R1-Core] Menghubungkan ke 192.168.1.1...",
        "[2025-01-15 09:00:03] [INFO    ] [R1-Core] ✓ Koneksi SSH berhasil",
        "[2025-01-15 09:00:05] [INFO    ] [R1-Core] ✓ Backup disimpan → backups/2025-01-15/R1-Core_090005.txt",
        "[2025-01-15 09:00:05] [INFO    ] [R2-Distribution] Menghubungkan ke 192.168.1.2...",
        "[2025-01-15 09:00:06] [INFO    ] [R2-Distribution] ✓ Koneksi SSH berhasil",
        "[2025-01-15 09:00:08] [INFO    ] [R2-Distribution] ✓ Backup disimpan → backups/2025-01-15/R2-Distribution_090008.txt",
        "[2025-01-15 09:00:10] [ERROR   ] [R3-Branch] ✗ Koneksi SSH gagal: Timeout",
        "[2025-01-15 09:00:10] [INFO    ] Backup selesai: 4 berhasil, 1 gagal dari 5 perangkat",
        "[2025-01-15 09:00:10] [INFO    ] Sesi selesai | Log: logs/automation_20250115_090001.log",
    ]

    print()
    for line in sample_logs:
        print(f"  {line}")
        time.sleep(0.05)


def main():
    demo_banner()
    print("  Memulai demo sistem Network Automation...\n")
    time.sleep(0.5)

    backup_results = demo_backup()
    time.sleep(0.5)

    push_results = demo_push()
    time.sleep(0.5)

    demo_logging()

    print("\n" + "="*62)
    print("  Demo selesai!")
    print("  Untuk penggunaan nyata dengan perangkat Cisco:")
    print("    1. Edit inventory.yaml dengan IP perangkat Anda")
    print("    2. pip install -r requirements.txt")
    print("    3. python main.py backup")
    print("="*62 + "\n")


if __name__ == "__main__":
    main()
