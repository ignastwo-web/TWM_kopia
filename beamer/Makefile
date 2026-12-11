.PHONY: build format

build:
	mkdir -p build
	xelatex -output-directory=build -interaction=nonstopmode -halt-on-error main.tex
	biber --input-directory=build --output-directory=build main
	xelatex -output-directory=build -interaction=nonstopmode -halt-on-error main.tex
	xelatex -output-directory=build -interaction=nonstopmode -halt-on-error main.tex

format:
	tex-fmt main.tex pages/*.tex
