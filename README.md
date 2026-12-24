# ISTU Journal LinkedIn posters

Daily poster images for the LinkedIn page of the International Journal of Interdisciplinary Research on Health, Society, and Technology (ISTU). Files in posters/ are public so LinkedIn can load them.

## ANK Consult LinkedIn posters

`ank/` holds the ANK Consult poster kit (`kit.py`, logo, Vazirmatn fonts, `example_spec.json`).
Render: `python3 ank/kit.py spec.json ank-posters/ANK_<YYYY-MM-DD>.png`. Posters in `ank-posters/` are public so LinkedIn can load them.

## PDF carousels

`carousel/carousel.py spec.json out.pdf` renders swipeable LinkedIn PDFs (brands: personal, istu, ank). Published PDFs live in `carousel/pdf/`. `carousel/personal_topics.json` is the topic queue of the personal profile.
