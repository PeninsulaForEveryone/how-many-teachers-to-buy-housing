.PHONY: data fetch build test serve card

data: fetch build

fetch:
	python3 -m pipeline.fetch $(ARGS)

build:
	python3 -m pipeline.build

test:
	node --test tests/*.test.mjs

card:            # needs Pillow
	python3 tools/make_og_card.py

serve:
	python3 -m http.server -d docs 8000
