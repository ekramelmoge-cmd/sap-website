# Somali American Partnerships website

Static site. The files at the top level are what is served.

- Figures, publications, datasets and form settings: `data/*.js`
- Photographs and logo files: `images/`
- Publication PDFs: `publications/`
- To change page copy (seven pages: home, about, work, public health, research, get involved, contact) or layout, edit `_source/build.py` and `_source/src/`, run `python3 _source/build.py --final`, and copy `_source/site/` to the top level.
