.PHONY: install run test benchmark docker-run clean
install:
	python -m pip install -r requirements.txt
run: install
	PYTHONPATH=src python src/run.py
test: install
	PYTHONPATH=src pytest -q
benchmark: install
	PYTHONPATH=src python scripts/benchmark.py
docker-run:
	docker build -t yubi-voiceguard .
	docker run --rm -p 8000:8000 -v voiceguard-data:/app/data yubi-voiceguard
clean:
	rm -rf .pytest_cache **/__pycache__
