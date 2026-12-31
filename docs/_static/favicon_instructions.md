# FASLR favicon

The Open loss triangle uses a black tip in light mode and a white tip in
dark mode. `favicon.js` follows the documentation theme, including its
automatic setting. The light PNG is the fallback when JavaScript is disabled.

To refresh both transparent PNGs from the repository root, run

```sh
inkscape faslr/style/icons/faslr.svg --export-width=32 --export-filename=docs/_static/favicon-32x32.png
inkscape faslr/style/icons/faslr-dark.svg --export-width=32 --export-filename=docs/_static/favicon-dark-32x32.png
```
