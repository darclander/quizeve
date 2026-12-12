
build:
	make -C frontend build
	rm -rf ./backend/static/
	cp -r ./frontend/public/ ./backend/static/
	cp -r ./sounds/ ./backend/static/

run:
	python3 ./backend/app.py

all: build run

.PHONY: build run
