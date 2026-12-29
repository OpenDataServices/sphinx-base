# Open Data Services Sphinx Base

The base Sphinx setup (myst-parser + internationalisation + Open Data Services
maintained extensions) for Open Data Services docs projects.

## Features

- Markdown support (thanks to myst-parser)
- Internationalisation
- Wrapping text in tables, to avoid having horizontal scrollbars
- Extra directives you can use, thanks to our extensions, see the docs of those for more information:
  - https://sphinxcontrib-opendataservices.readthedocs.io/en/latest/
  - https://sphinxcontrib-opendataservices-jsonschema.readthedocs.io/en/latest/use.html

## Building the documentation

### Build the docs locally

You need Python 3.13 or later.

Assuming a unix based system:

```
# Make sure you have python3 venv, e.g. for Ubuntu
# If you're not sure, try creating a venv, and see if it errors
sudo apt-get install python3-venv

# Install submodules
git submodule init
git submodule update

# Create a venv
python3 -m venv .ve    

# Enter the venv, needs to be run for every new shell
source .ve/bin/activate

# Install requirements
pip install --upgrade pip setuptools
pip install -r requirements.txt

# Build the docs
cd docs
make dirhtml
```

Built docs are in `docs/_build/dirhtml`.

Viewing the docs:

```
cd _build/dirhtml
python -m http.server
```

Then go to http://localhost:8000/ in a browser.

Alternatively, serve the docs and rebuild them whenever you save a change. From the
`docs` directory:

```
make autobuild
```

Then go to http://localhost:8000/ in a browser. Press Ctrl+C to stop.

### Building on readthedocs

Initial setup:

- Select your repo at: https://readthedocs.org/dashboard/import/
- Tick: "Edit advanced project options:"
- Click "Next" button
- Documentation type: "Sphinx HtmlDir"
- Click "Finish" button
- Click "Admin" button, then "Advanced Settings" in the left hand nav
- Requirements file: `requirements.txt`
- Python interpreter: "CPython 3.x"
- Click "Submit" button

### Translations

Translations are generally done using this transifex project.
Create one at https://www.transifex.com/OpenDataServices/add/ :

- Select "Public project" and "File-based Project".
- Add the url of the project to this README, e.g. https://www.transifex.com/OpenDataServices/sphinx-base/dashboard/

How to push new text up to Transifex:

First, do a local build, then:

```
cd docs
make gettext
sphinx-intl update-txconfig-resources --transifex-project-name <project-name>
tx push -s
```

When the translations are filled in transifex you need to run:

```
tx pull -a -f
```

These should then be committed and then pushed to GitHub (so that actual
deployed translations are always version controlled).

Running the build in another language:

```
make -e SPHINXOPTS="-D language='<language code>'" html
```

If translations are added locally, these can also be pushed up to Transifex:

```
tx push -t --skip
```

## Checks

GitHub Actions runs these checks on pull requests, and on pushes to `main`.

- [Markdown formatting](#markdown-formatting) (`.github/workflows/mdformat.yml` / `.mdformat.toml`)
- [Spelling](#spelling) (`.github/workflows/typos.yml` / `.typos.toml`)
- [Sphinx build](#sphinx-build) (`.github/workflows/sphinx-build.yml`)
- [Links](#links) (`.github/workflows/linkcheck.yml` / `linkcheck_` settings in `docs/conf.py`)
- [Python code](#python-code) (`.github/workflows/lint.yml` / `setup.cfg`)

To run the checks locally, install the development requirements in your venv:

```
pip install -r requirements-dev.txt
```

### Markdown formatting

To format all Markdown files, from the root of the repository:

```
mdformat .
```

To report unformatted files without changing them, use `mdformat --check .`

**Don't use mdformat in projects that use MyST's colon fences** (`:::{note}`). It breaks them, by changing them to `:::\{note}` ([mdformat-myst issue 13](https://github.com/executablebooks/mdformat-myst/issues/13)). Use backtick fences instead.

### Spelling

To check the spelling in Markdown, reStructuredText, JSON and CSV files, from the root of the repository:

```
typos
```

To correct the mistakes automatically, use `typos --write-changes`, then review the changes.

The check looks for common misspellings, so it won't find every mistake. It doesn't check grammar.

To accept a word or skip a file, edit `.typos.toml`. You can also use it to choose which variety of English to enforce, by changing `locale`.

### Sphinx build

To check that the docs build without errors or warnings, from the `docs` directory:

```
make clean dirhtml SPHINXOPTS="-W --keep-going"
```

Projects that use Read the Docs don't need this workflow if they build pull requests and set `fail_on_warning: true` in `.readthedocs.yaml`, as this repository does. It's intended for projects that are hosted elsewhere.

### Links

To check for broken links to other websites, from the `docs` directory:

```
make linkcheck
```

A link can fail even though it works in a browser, because some websites block automated requests. To skip a link, add a regular expression that matches it to `linkcheck_ignore` in `docs/conf.py`. To skip whole pages, use `linkcheck_exclude_documents`.

### Python code

To sort imports and format all Python files, from the root of the repository:

```
isort .
black .
```

To check for errors, such as unused imports:

```
flake8
```

To report badly formatted files without changing them, use `isort --check .` and `black --check .`

### Configuring the checks

By default, you can merge a pull request even if a check fails. To prevent that, import the rules in `.github/rulesets/main.json`. GitHub doesn't copy these settings when you create a repository from a template, so you need to do this once for each repository:

1. In the repository on GitHub, go to **Settings**, then **Rules**, then **Rulesets**.

1. Select **New ruleset**, then **Import a ruleset**, and open your copy of `main.json`.

1. Remove any checks that the project doesn't use. Otherwise, GitHub waits for them to run and blocks every merge.

1. Select **Create**.

The rules apply to the default branch. They also stop anyone from pushing changes straight to it, because the checks need to pass first. The link check isn't included, so that a problem with another website can't stop you from merging.
