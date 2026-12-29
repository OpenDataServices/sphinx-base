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

The workflow uses Python 3.14 by default. To use a different version, set `python-version` in the workflow file that calls it:

```yaml
jobs:
  sphinx-build:
    uses: OpenDataServices/sphinx-base/.github/workflows/sphinx-build.yml@main
    with:
      python-version: "3.12"
```

### Links

To check for broken links to other websites, from the `docs` directory:

```
make linkcheck
```

A link can fail even though it works in a browser, because some websites block automated requests. To skip a link, add a regular expression that matches it to `linkcheck_ignore` in `docs/conf.py`. To skip whole pages, use `linkcheck_exclude_documents`.

Don't make this a required check in GitHub, because a problem with another website would stop you from merging pull requests.

As with the Sphinx build, you can set `python-version` in the workflow file that calls this one.

### Reusing the checks in other projects

Each check has its own workflow, so that you can choose which to use. The workflows run in your project, using your project's own configuration and requirements.

To add a check to a project:

1. Copy the check's configuration file, if it has one, and edit it to suit the project. The list in [Checks](#checks) shows the files for each check.

1. Add any development packages that the check needs to `requirements-dev.in`, copying the file from this repository if the project doesn't have one. Then compile it:

   ```
   pip-compile requirements-dev.in
   ```

1. Install the development requirements, run the check locally and fix any problems.

1. Create a workflow file in `.github/workflows` that calls the workflow in this repository:

   ```yaml
   name: <check>

   on:
     push:
       branches: [main]
     pull_request:

   permissions:
     contents: read

   jobs:
     <check>:
       uses: OpenDataServices/sphinx-base/.github/workflows/<check>.yml@main
   ```

1. Commit the changes, including `requirements-dev.txt` if you compiled it, because the workflow installs from it.

#### Example: Markdown formatting

1. Copy `.mdformat.toml` and edit `exclude` to list any files that shouldn't be formatted.

1. Add `mdformat` and `mdformat-myst` to `requirements-dev.in`, and compile it.

1. Run `mdformat .` to format the existing files, and check that the docs still build.

1. Create `.github/workflows/mdformat.yml`, using the template above with `mdformat` in place of `<check>`.

1. Commit the changes.
