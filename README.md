# 🌐 Network Automation Configuration System

> Sistem otomatisasi konfigurasi perangkat jaringan berbasis Python + Netmiko

---

## 📋 Deskripsi Proyek

Sistem ini dikembangkan untuk mengotomatisasi proses konfigurasi dan backup perangkat jaringan (router & switch Cisco) menggunakan Python. Menggantikan proses konfigurasi manual yang lambat dan rentan kesalahan dengan solusi otomatis yang efisien dan skalabel.

---

## 🏗️ Arsitektur Sistem

```
network-automation/
├── main.py               # Entry point utama (CLI)
├── demo.py               # Demo simulasi tanpa perangkat nyata
├── inventory.yaml        # Data perangkat jaringan
├── requirements.txt      # Dependency Python
│
├── modules/
│   ├── __init__.py
│   ├── inventory.py      # Manajemen data perangkat
│   ├── logger.py         # Pencatatan aktivitas
│   ├── connection.py     # Koneksi SSH via Netmiko
│   ├── backup.py         # Backup running-config
│   └── push_config.py    # Push konfigurasi massal
│
├── configs/              # Template konfigurasi CLI
│   ├── ntp.txt
│   └── syslog.txt
│
├── backups/              # File backup (auto-generated)
│   └── YYYY-MM-DD/
│       └── DeviceName_HHMMSS.txt
│
└── logs/                 # Log aktivitas (auto-generated)
    └── automation_YYYYMMDD_HHMMSS.log
```

---

## ✨ Fitur Utama

| Fitur | Deskripsi |
|-------|-----------|
| 🔌 **Multi-Device** | Terhubung ke banyak perangkat sekaligus |
| 💾 **Backup Otomatis** | Simpan running-config per tanggal secara terstruktur |
| 📤 **Push Massal** | Kirim konfigurasi yang sama ke semua perangkat |
| 📋 **Logging** | Catat seluruh aktivitas untuk audit & troubleshooting |
| ⚠️ **Error Handling** | Tangani koneksi gagal, timeout, auth error |

---

## 🚀 Cara Instalasi

### 1. Clone / Download Proyek
```bash
git clone <repo-url>
cd network-automation
```

### 2. Buat Virtual Environment (Direkomendasikan)
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux / Mac
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

---

## ⚙️ Konfigurasi

### Edit `inventory.yaml`

Tambahkan data perangkat jaringan Anda:

```yaml
devices:
  - name: "R1-Core"
    host: "192.168.1.1"        # IP perangkat
    device_type: "cisco_ios"   # Tipe perangkat
    username: "admin"
    password: "admin123"
    secret: "enable123"        # Enable password
    port: 22
    location: "Server Room A"
    role: "core-router"
    tags:
      - core
      - production
```

**Device type yang didukung:** `cisco_ios`, `cisco_xe`, `cisco_xr`, `cisco_nxos`

---

## 📖 Cara Penggunaan

### 🔵 Jalankan Demo (Tanpa Perangkat Nyata)
```bash
python demo.py
```

### 🟢 Backup Konfigurasi

```bash
# Backup semua perangkat
python main.py backup

# Backup perangkat dengan tag tertentu
python main.py backup --tag core

# Backup satu perangkat saja
python main.py backup --name R1-Core
```

### 🟡 Push Konfigurasi

```bash
# Push perintah langsung (pisahkan dengan ;)
python main.py push --cmd "ntp server 1.1.1.1; logging 10.0.0.1"

# Push menggunakan file template
python main.py push --template ntp.txt

# Push ke perangkat tertentu saja
python main.py push --template syslog.txt --tag production
```

### 🔴 Cek Status Perangkat

```bash
python main.py status
```

### 📁 Lihat Daftar Backup

```bash
python main.py list-backups
python main.py list-backups --name R1-Core
```

---

## 📦 Dependencies

| Library | Versi | Fungsi |
|---------|-------|--------|
| `netmiko` | ≥4.3.0 | Koneksi SSH ke perangkat jaringan |
| `paramiko` | ≥3.4.0 | SSH protocol (dependency netmiko) |
| `PyYAML` | ≥6.0.1 | Parsing file inventory YAML |

---

## 🧪 Simulasi dengan GNS3 / Packet Tracer

1. **Buat topologi** dengan router/switch Cisco di GNS3 atau Cisco Packet Tracer
2. **Aktifkan SSH** di setiap perangkat:
   ```
   ip domain-name lab.local
   crypto key generate rsa modulus 1024
   ip ssh version 2
   username admin privilege 15 secret admin123
   line vty 0 4
    transport input ssh
    login local
   ```
3. **Update `inventory.yaml`** dengan IP yang sesuai
4. Jalankan `python main.py backup`

---

## 📊 Contoh Output

### Backup
```
  HASIL BACKUP:
  DEVICE          | HOST          | STATUS  | SIZE
  ────────────────────────────────────────────────
  R1-Core         | 192.168.1.1   | success | 1823
  R2-Distribution | 192.168.1.2   | success | 1456
  SW1-Access      | 192.168.1.10  | success | 1205
  R3-Branch       | 10.0.0.1      | failed  | 0
```

### Log Aktivitas
```
[2025-01-15 09:00:01] [INFO    ] Sesi dimulai | Command: backup
[2025-01-15 09:00:03] [INFO    ] [R1-Core] ✓ Koneksi SSH berhasil
[2025-01-15 09:00:05] [INFO    ] [R1-Core] ✓ Backup → backups/2025-01-15/R1-Core_090005.txt
[2025-01-15 09:00:10] [ERROR   ] [R3-Branch] ✗ Koneksi SSH gagal: Timeout
```

---

## 👤 Profil Proyek

- **Teknologi:** Python 3.x, Netmiko, Paramiko, PyYAML
- **Kategori:** Network Automation, DevOps, System Administration
- **Target Perangkat:** Cisco IOS Router & Switch
- **Protokol:** SSH

---

## 📄 Lisensi

Proyek ini dibuat untuk keperluan portofolio pribadi.
