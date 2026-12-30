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
- [JSON files](#json-files) (`.github/workflows/pytest.yml` / `tests`)

To run the checks locally, install the development requirements in your venv:

```
pip install -r requirements-dev.txt
```

### If a check fails

1. At the bottom of the pull request on GitHub, find the check with a red cross and select it to open its log. The step that failed is marked with a red cross too.

1. Find the error in the log. It usually names the file that has the problem.

1. Follow the guidance for the check below to fix the problem, then run the check locally to confirm that it passes.

1. Commit and push your changes. The checks run again automatically.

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

### Reading test results

The remaining checks are tests, which you run using a tool called pytest. To run all the tests, from the root of the repository:

```
pytest
```

If the last line says that all the tests passed, there's nothing to fix. Otherwise, look for the "warnings summary" section. It lists the name of each test that failed, followed by the files that have problems. For example, in this shortened output, the `test_indent` test failed because of `schema/example_schema.json`:

```
=============================== warnings summary ===============================
tests/test_json.py::test_indent
  .../util.py:71: UserWarning: ERROR: .../schema/example_schema.json is not indented as expected, run: ocdskit indent .../schema/example_schema.json
    warnings.warn("ERROR: " + warn_message.format(*args))
```

The important part is the text after `ERROR:`. You can ignore the lines that mention `util.py` or `warnings.warn`, which refer to the code that runs the test.

To find out what a test checks and how to fix the problem, look up its name in the sections below. To run one file of tests, use its path, for example `pytest tests/test_json.py`

### JSON files

These tests are in `tests/test_json.py`. If a file fails `test_valid`, fix that first. The other tests can't check a file with a syntax error, and `ocdskit indent` deletes repeated keys without warning you.

To skip a directory, add it to `EXCLUDED` in `tests/__init__.py`.

#### test_valid

The file has a syntax error, such as a missing comma, or an object has the same key twice.

- For a syntax error, go to the line and column in the message. The mistake is often at the end of the line before.
- For a repeated key, the message gives only the name of the key. Find it in the file, then rename or remove one of them.

#### test_not_empty

The file has no content, or only an empty object (`{}`) or array (`[]`).

Add the missing content, or delete the file if you don't need it.

#### test_indent

The file's indentation or line breaks aren't in the standard format.

Run `pytest` locally, then run the `ocdskit indent` command in the message. It corrects the file for you.

### Configuring the checks

By default, you can merge a pull request even if a check fails. To prevent that, import the rules in `.github/rulesets/main.json`. GitHub doesn't copy these settings when you create a repository from a template, so you need to do this once for each repository:

1. In the repository on GitHub, go to **Settings**, then **Rules**, then **Rulesets**.

1. Select **New ruleset**, then **Import a ruleset**, and open your copy of `main.json`.

1. Remove any checks that the project doesn't use. Otherwise, GitHub waits for them to run and blocks every merge.

1. Select **Create**.

The rules apply to the default branch. They also stop anyone from pushing changes straight to it, because the checks need to pass first. The link check isn't included, so that a problem with another website can't stop you from merging.
