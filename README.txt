Wpływ antydumpingu na handel międzynarodowy
===========================================

Model grawitacyjny dla przekroju 2015. H1 (efekt bezpośredni): postępowania wobec partnera zmniejszają
import od niego. H2 (efekt mrożący): kraj częściej stosujący antydumping importuje mniej od wszystkich. Treść zadania: zagadnienie.txt.

Pliki
-----
01-data-and-sample.ipynb  surowe dane -> data/sample.parquet, opis kształtu i rozkładu próby
02-analysis.ipynb         data/sample.parquet -> regresje -> tabele
countries.py              kody krajów i unie celne używane przy łączeniu danych
data/                     dane źródłowe (WITS, CEPII, WTO) i sample.parquet, data/raw/ jest poza repozytorium
beamer/                   prezentacja, beamer/tabele/ generuje 02-analysis.ipynb

Uruchomienie
------------
uv run jupyter nbconvert --to notebook --execute --inplace 01-data-and-sample.ipynb
                             # przygotowanie danych, zapisuje data/sample.parquet
uv run jupyter nbconvert --to notebook --execute --inplace 02-analysis.ipynb
                             # estymacja, zapisuje beamer/tabele/
uv run jupyter lab           # notatnik w przeglądarce
cd beamer && make build      # prezentacja -> beamer/build/main.pdf (XeLaTeX + Biber)
