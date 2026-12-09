.PHONY: install test run lint clean

install:
	python3 -m pip install -r requirements.txt

test:
	python3 -m pytest -v

run:
	./run.sh -i examples/game_server.conf -o out.toml

lint:
	python3 -m flake8 --max-line-length=80 src tests

clean:
	rm -rf .pytest_cache out.toml
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
