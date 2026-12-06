PREFIX ?= /data/data/com.termux/files/usr

.PHONY: all test install release

all: test

test:
	./tests/smoke.sh
	./tests/test_admin_server.sh

install:
	PREFIX=$(PREFIX) ./install.sh

release:
	@test -n "$(V)" || { echo "Pakai: make release V=2.2.0"; exit 1; }
	git tag -a "v$(V)" -m "mvp789 CLI v$(V)"
	git push origin "v$(V)"
