# mvp789 CLI

CLI Bash untuk mengelola aplikasi Android **MVP789** (`com.mvp789.com2`) dari
Termux di perangkat yang sama — tanpa perlu root.

Dibuat karena aplikasi hanya menyediakan antarmuka sentuh, sedangkan pengguna
Termux ingin membuka, memasang, dan memeriksa aplikasi langsung dari terminal.

## Fitur

- **Buka aplikasi** dari terminal (`start`) lewat wrapper `termux-am`
- **Deteksi APK otomatis** di folder Download (nama file APK berubah-ubah)
- **Installer** terintegrasi: `install`, `update`, `reinstall`, `uninstall`
- **Diagnosa** lingkungan dengan `doctor`
- **Output JSON** (`--json`) untuk integrasi skrip
- **Log** aplikasi: `logs 20` atau ikuti realtime dengan `logs -f`
- **Sesi berbatas waktu**: `play 30` membuka aplikasi lalu mengembalikannya ke
  home setelah 30 menit (bisa dibatalkan dengan `play stop`); batas harian
  dengan `play limit 60` dan cek pemakaian `play today`
- Metadata APK: package, versi, SDK, izin (`info`)
- Warna otomatis (matikan dengan `NO_COLOR=1`)

## Kebutuhan

- Android + Termux (proyek ini dikembangkan di Android 15, MIUI/HyperOS)
- Paket `termux-am` (menyediakan perintah `am` yang berjalan sebagai Termux)
- `aapt` (dari paket `aapt`), `termux-tools`, `coreutils`
- Untuk admin server: `python3` dan `curl`
- Aplikasi MVP789 terpasang (opsional untuk perintah `info`/`update`)

## Instalasi

```bash
git clone <repo> mvp789-cli && cd mvp789-cli
./install.sh
# autocomplete (opsional):
echo 'eval "$(mvp789 completion bash)"' >> ~/.bashrc
```

## Pemakaian

```
mvp789 [--json] <perintah> [argumen]

  start|open            Buka aplikasi
  background|home       Kembali ke home screen (minimalkan)
  restart               Home lalu buka kembali
  play [menit|stop|status|today|limit]  Sesi bermain berbatas waktu (default 30 menit)
  stop                  Tutup paksa (butuh shell/root; biasanya gagal)
  status                Status terpasang + versi
  info                  Metadata APK terbaru
  apk                   Lokasi APK terbaru yang terdeteksi
  update                Pasang APK terbaru dari Download
  install [apk]         Buka dialog installer
  reinstall [apk]       Buka installer lalu ingatkan start
  uninstall             Dialog uninstall sistem
  settings              Halaman pengaturan aplikasi
  logs [-f] [n]         Log terakhir / ikuti log
  admin [status|url|token|open]  Admin server lokal (default: status)
  doctor                Cek kesehatan lingkungan & dependensi
  version               Versi CLI dan aplikasi
  completion [bash]     Script autocomplete
```

Contoh:

```bash
$ mvp789 doctor
✓ bash tersedia
✓ wrapper am (termux-am)
...
$ mvp789 --json status
{"package":"com.mvp789.com2","installed":true,...}
$ m789 start          # alias pendek m789
```

Variabel lingkungan:

| Variabel | Fungsi |
|---|---|
| `MVP789_APK` | Paksa memakai file APK tertentu |
| `MVP789_ADMIN_URL` | URL admin server (default `http://127.0.0.1:8787`) |
| `MVP789_ADMIN_TOKEN` | Token admin server (default baca dari config) |
| `NO_COLOR` | Matikan warna output |

## Admin server lokal

`server/admin_server.py` adalah server HTTP kecil (hanya loopback) untuk
mengelola MVP789 dari browser atau curl:

```bash
MVP789_ADMIN_TOKEN=rahasia python3 server/admin_server.py   # http://127.0.0.1:8787
```

| Rute | Metode | Fungsi |
|---|---|---|
| `/` | GET | Dashboard mini (HTML) |
| `/health` | GET | Cek hidup server |
| `/status`, `/info`, `/doctor`, `/version`, `/apk` | GET | Info (sama seperti CLI) |
| `/logs?n=50` | GET | Log terakhir |
| `/start`, `/background`, `/restart`, `/update`, `/install`, `/settings`, `/uninstall` | POST | Aksi |
| `/start?token=...` | POST | Aksi dengan token via query |

Contoh:

```bash
mvp789 admin           # kesehatan server + status aplikasi
mvp789 admin url       # http://127.0.0.1:8787
mvp789 admin token     # token (dari ~/.config/mvp789/admin-token)
mvp789 admin open      # buka dashboard di browser

TOK=$(mvp789 admin token)
curl -H "Authorization: Bearer $TOK" http://127.0.0.1:8787/status
curl -X POST -H "Authorization: Bearer $TOK" http://127.0.0.1:8787/start
```

Jika `MVP789_ADMIN_TOKEN` diisi, semua rute selain `/` dan `/health`
mewajibkan header `Authorization: Bearer <token>` (atau `?token=`).
Atur port dengan `MVP789_ADMIN_PORT` (default 8787). Token disimpan di
`~/.config/mvp789/admin-token` (chmod 600).

Contoh konfigurasi supervisor ada di `deploy/mvp789-admin.conf.example`.

### Monitor admin server

`server/monitor.py` memantau admin server dan mencatat kemunculan ID target
(default `2390650`) ke `/var/lib/mvp789-monitor/hits.log`:

```
2026-12-07T01:02:06+07:00 [HIT] 127.0.0.1 - "GET /?id=2390650 HTTP/1.1" 200 -
2026-12-07T01:02:21+07:00 [DOWN] http://127.0.0.1:8787
2026-12-07T01:02:36+07:00 [UP] http://127.0.0.1:8787
```

Atur target/interval dengan `MVP789_MONITOR_TARGET` dan
`MVP789_MONITOR_INTERVAL`. Contoh config supervisor:
`deploy/mvp789-monitor.conf.example`. Cek hasil: `tail -f /var/lib/mvp789-monitor/hits.log`

## Batasan

Android tidak mengizinkan aplikasi biasa (Termux) menghentikan aplikasi lain,
jadi `stop` tidak bisa bekerja tanpa akses shell/root yang sah. Gunakan
`background` atau app switcher. Pemasangan APK juga harus dikonfirmasi lewat
dialog installer di layar perangkat.

## Struktur

```
mvp789-cli/
├── bin/mvp789              # skrip utama
├── completions/            # autocomplete bash
├── server/
│   ├── admin_server.py     # admin server lokal (HTTP loopback)
│   └── monitor.py          # monitor admin server + ID target
├── deploy/                 # contoh config supervisor
├── tests/
│   ├── smoke.sh            # smoke test CLI
│   └── test_admin_server.sh # test admin server
├── install.sh
├── Makefile                # make test / install / release
├── CHANGELOG.md
└── LICENSE
```

## Lisensi

[MIT](LICENSE) © 2026 The mvp789 CLI Authors.
