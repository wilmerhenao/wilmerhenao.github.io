# Wilmer Emisser Henao · Publications

[Browse the archive](https://wilmerhenao.github.io/) · [Download the bibliography](https://wilmerhenao.github.io/publications.bib)

Research in mathematical finance, portfolio choice and statistical learning. Each paper has a permanent page with its abstract, a PDF and a BibTeX citation. The archive groups papers by year.

## Maintaining the archive

The catalog lives in [publications.json](publications.json). GitHub Pages serves the generated files directly from the root of the `master` branch. The generator uses only the Python 3.10+ standard library.

1. Choose a stable lowercase identifier with letters, digits and hyphens. Add the public PDF at `papers/<id>/<id>.pdf`.
2. Add a record to the catalog following the existing example. Use a unique `cite_key`, a `YYYY-MM` date, an array of authors and a string for the version. Leave the subtitle empty when appropriate. Omit `interactive` for papers without a custom figure.
3. Generate a first-page thumbnail with Poppler, rebuild the archive and preview it locally. Replace `paper-id` below with the identifier from the catalog.

```sh
id=paper-id
pdftoppm -f 1 -l 1 -scale-to 860 -singlefile -png "papers/$id/$id.pdf" "papers/$id/cover"
python3 build.py
python3 -m http.server 8000 --bind 127.0.0.1
```

Open [the local archive](http://127.0.0.1:8000/), check the paper page, PDF and citation, then commit the catalog, public assets and generated files together. Keep the identifier unchanged when updating a preprint so existing links continue to work.

The optional `code` field links to a GitHub repository. Use `bib_authors` for BibTeX names with compound surnames. Once a DOI resolves, enter it in `doi` without the URL prefix and rebuild to update the page, citation metadata and bibliography.

## Numerical illustration

The [portfolio learning preprint](https://wilmerhenao.github.io/papers/merton-regret/) includes an interactive illustration of Table 3. The browser reads precomputed values from `papers/merton-regret/learning.json`. The paper, PDF and citation links remain accessible without JavaScript.
