The FASLR documentation can be found by going to:

https://faslr.com/docs

# Style Guide

Due to the documentation's current reliance on [PyData Sphinx Theme](https://pydata-sphinx-theme.readthedocs.io/en/stable/), the styling is subject to change as new versions are released. However, there are some things that I'd like to keep consistent, so here's a checklist of things to adjust if a new version changes the look and feel of things:

- Landing page should only be as big as what you'd see on a standard 4k monitor (that is, the user should be able to see the entire landing page without having to scroll.
- The gallery page should not have sidebars on either side.

# Local builds

Run `make -C docs html SPHINXOPTS=-W` from the repository root with Python
3.14 and uv. This generates the screenshots and builds the site. Open
`docs/_build/html/index.html` to preview it. See [Screenshots and Media](contributing/screenshots.rst)
for the isolated renderer, image conventions and comparison reports.

# Deployment

The [Docs workflow](../.github/workflows/docs.yml) builds HTML and the sample
database with uv on the runner. For same-repository pull requests other
than Dependabot updates, it publishes only the HTML under
`/var/www/faslr.com/previews/pr-<number>/`. The SSH user needs permission
to create and remove directories there. The [cleanup workflow](../.github/workflows/docs-preview-cleanup.yml)
removes that directory when the pull request closes.

Only pushes to `main` publish the production site.
The server unpacks the files into a temporary directory and runs
`bash docs/build_docs.sh` there. The script expects the [SchemaSpy dependencies](db/README.md)
under `/root/schema` and the website and media checkout under `/var/www/faslr.com`.
The server does not need a FASLR checkout or a Python environment for this job.
