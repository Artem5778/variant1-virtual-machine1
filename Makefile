.PHONY: test run clean

test:
	python -m unittest discover -s tests -v

run: test

clean:
	python -c "from pathlib import Path; import shutil; shutil.rmtree('build', ignore_errors=True)"
