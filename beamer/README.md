# beamer

A minimal, widescreen (16:9) LaTeX Beamer presentation.

## Build

Install a TeX distribution with XeLaTeX, Biber, Beamer, and biblatex (for example, TeX Live or MacTeX), then run:

```sh
make build
```

The output is `build/main.pdf`, with temporary build files also in `build/`.

## Format

Install `tex-fmt` (`brew install tex-fmt` on macOS), then run:

```sh
make format
```
