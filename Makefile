

build:
	powershell -Command "cd frontend; npm run build"
	rm -rf ./backend/static/
	cp -r ./frontend/public/ ./backend/static/
	cp -r ./sounds/ ./backend/static/

run:
	python ./backend/app.py

all: build run

.PHONY: build run
