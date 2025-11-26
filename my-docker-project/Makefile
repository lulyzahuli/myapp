# Makefile for building and managing the Docker project

.PHONY: build up down clean

build:
	docker build -t my-docker-project .

up:
	docker-compose up -d

down:
	docker-compose down

clean:
	docker rmi my-docker-project
	docker system prune -f