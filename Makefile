.PHONY: up down restart generate load test dbt dashboard
up:
	docker compose up -d --build postgres app
down:
	docker compose down
restart:
	docker compose down && docker compose up -d --build postgres app
generate:
	python src/generator/generate_source_data.py --customers 500 --orders 5000 --seed 42
load:
	docker compose run --rm app
test:
	python -m pytest -q
dbt:
	docker compose run --rm app dbt run --project-dir dbt --profiles-dir dbt
