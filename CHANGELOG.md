# Changelog

Semua perubahan penting pada proyek ini didokumentasikan di sini.
Format mengikuti [Keep a Changelog](https://keepachangelog.com/) dan
[Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added
- Server admin lokal (`server/admin_server.py`): dashboard HTML, auth token,
  endpoint JSON untuk status/info/doctor/logs dan aksi start/restart/update.
- Konfigurasi supervisor contoh (`deploy/mvp789-admin.conf.example`).
- Test server admin (`tests/test_admin_server.sh`).

### Changed
- `.gitignore`: abaikan `.admin-token`.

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
