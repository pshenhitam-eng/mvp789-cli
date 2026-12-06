# Changelog

Semua perubahan penting pada proyek ini didokumentasikan di sini.
Format mengikuti [Keep a Changelog](https://keepachangelog.com/) dan
[Semantic Versioning](https://semver.org/).

## [2.4.0] - 2026-12-07

### Added
- `mvp789 play today` dan `mvp789 play limit [menit]`: batas pemakaian harian
  (0 = tanpa batas). Sesi dipotong sesuai sisa kuota dan ditolak saat kuota
  habis.

## [2.3.0] - 2026-12-07

### Added
- `mvp789 play [menit|stop|status]`: sesi bermain berbatas waktu; aplikasi
  dikembalikan ke home screen + notifikasi saat waktu habis.
- `server/monitor.py`: monitor admin server (UP/DOWN) dan pencatat kemunculan
  ID target (default `2390650`) ke `/var/lib/mvp789-monitor/hits.log`.
- `deploy/mvp789-monitor.conf.example`.

## [2.2.0] - 2026-12-07

### Added
- Perintah `mvp789 admin [status|url|token|open]` untuk admin server lokal.
- Server admin lokal (`server/admin_server.py`): dashboard HTML, auth token,
  endpoint JSON untuk status/info/doctor/logs dan aksi start/restart/update.
- Konfigurasi supervisor contoh (`deploy/mvp789-admin.conf.example`).
- Test server admin (`tests/test_admin_server.sh`).
- `Makefile`: `make test`, `make install`, `make release V=x.y.z`.

### Changed
- Token admin server disimpan di `~/.config/mvp789/admin-token` (chmod 600),
  dibaca CLI lewat `mvp789 admin token`.
- `install.sh` juga memasang admin server dan contoh config supervisor.
- `completions/mvp789.bash`: tambah subperintah `admin`.

## [2.1.0] - 2026-12-07

### Added
- Lisensi MIT (`LICENSE`) dan header SPDX pada skrip.
- Struktur proyek: `bin/`, `completions/`, `tests/`, `install.sh`.
- `README.md` dan `CHANGELOG.md`.
- Smoke test (`tests/smoke.sh`).
- Completion bash sebagai file terpisah (`completions/mvp789.bash`).

### Changed
- Versi CLI kini semver (`2.1.0`).

## [2.0.0] - 2026-12-07

### Added
- Deteksi APK otomatis di folder Download (dengan cache).
- Perintah `doctor` untuk diagnosa lingkungan.
- Flag `--json` untuk `status`, `info`, `version`, dan `update`.
- Perintah `update`, warna output, dan alias aman `m789`.
- Override APK via variabel lingkungan `MVP789_APK`.

### Fixed
- Ekspansi glob `$dirs/*.apk` hanya mencakup direktori terakhir
  (word splitting); diganti dengan loop per direktori + `while read`.

## [1.1.0] - 2026-12-07

### Added
- `background`, `settings`, `uninstall`, `reinstall`, `logs -f`,
  `version`, `apk`, dan `completion`.

## [1.0.0] - 2026-12-07

### Added
- Rilis awal: `start`, `stop`, `restart`, `status`, `info`, `install`,
  `logs`, dan `help`.
