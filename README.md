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
- [JSON files](#json-files) (`.github/workflows/pytest.yml` / `tests/test_json.py`)
- [JSON Schema files](#schemas) (`.github/workflows/pytest.yml` / `tests/test_schema.py`)
- [CSV files](#csv-files) (`.github/workflows/pytest.yml` / `tests/test_csv.py`)
- [Codelists](#codelists) (`.github/workflows/pytest.yml` / `tests/test_codelists.py`)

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

If the last line says that all the tests passed, there's nothing to fix. Otherwise, look for the "warnings summary" section. It lists the name of each test that failed, followed by the files that have problems. For example, in this output, the `test_indent` test failed because of `schema/example_schema.json`:

```
=============================== warnings summary ===============================
tests/test_json.py::test_indent
  ERROR: schema/example_schema.json is not indented as expected, run: ocdskit indent schema/example_schema.json
```

If a failed test isn't listed there, look for its message in the "FAILURES" section instead.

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

Run the `ocdskit indent` command in the message, from the root of the repository. It corrects the file for you.

### Schemas

These tests are in `tests/test_schema.py`. They check the JSON Schema files in the `schema` directory.

If a schema fails `test_metaschema` or `test_ref`, fix that first, because those problems can cause other tests to fail too.

Most messages end with the location of the problem in the schema. For example, `/$defs/Document/properties/title` is the `title` field in the `Document` definition, under `$defs`. If there's nothing after "at", the problem is at the top level of the schema.

Some tests allow exceptions, for when there's a good reason not to follow the rule. To add one, edit the test: a comment shows you what to add.

#### test_schemas_found

There are no schemas in the `schema` directory, so the other tests have nothing to check.

Add a schema to the directory. If there's already one there, check that it passes the tests for [JSON files](#json-files).

#### test_metaschema

The schema breaks the rules for writing schemas, which are defined in a file called a metaschema.

- "Unevaluated properties are not allowed" means that a keyword isn't recognised. It's usually misspelled, such as `titles` instead of `title`.
- "is not valid under any of the given schemas" usually means that a keyword has the wrong value, such as `"type": "text"` instead of `"type": "string"`.

The metaschema is `tests/schema/metaschema.json`. It's a copy of version 2.0.0 of the metaschema from [json-schema-extension](https://github.com/OpenDataServices/json-schema-extension), which adds keywords such as `codelist` to JSON Schema.

#### test_ref

A `$ref` refers to something that doesn't exist.

Check the spelling of the `$ref`, and that the definition it refers to is in `$defs`.

#### test_metadata

The schema, or one of its fields or definitions, has no `title`, `description` or `type`.

Add the missing keyword.

#### test_array_items

A field is an array, but doesn't say what the array contains.

Add `items` to the field.

#### test_items_type

An array contains a type of value that isn't expected. By default, arrays can contain strings, numbers or other arrays.

If the array contains objects, add a definition for the object to `$defs`, and refer to it using `$ref`. To allow another type, such as integers, add an exception.

#### test_null_type

A field's `type` includes `null`.

Remove `null`. If the field is optional, leave it out of the `required` list instead.

#### test_letter_case

A field name isn't in camelCase (such as `startDate`), or the name of a definition isn't in PascalCase (such as `ContactPoint`). Names can only contain the letters A to Z, so numbers and underscores aren't allowed.

Rename the field or definition, or add an exception.

#### test_object_id

An array contains objects that don't have an `id` field, or whose `id` field isn't required. Identifiers make it possible to refer to an object, and to tell whether two objects are the same.

Add an `id` field to the object's definition, and add `id` to its `required` list. Some objects might not need an identifier, such as links or addresses. In that case, add an exception.

#### test_strict

The schema allows empty strings, arrays or objects, or arrays with repeated items.

Run the `ocdskit schema-strict` command in the message, from the root of the repository. It adds the missing rules for you, such as `minLength`.

### CSV files

These tests are in `tests/test_csv.py`.

If a file fails `test_encoding`, `test_columns` or `test_rows`, fix that first, because those problems can cause other tests to fail too.

Row numbers in the messages count the header as row 1, like in a spreadsheet.

#### test_encoding

The file isn't saved in the format that the tests expect, called UTF-8. This often happens when you save a CSV file in Excel. It can stop software from reading the file, or change accented letters and symbols.

To fix it in VS Code:

1. Open the file, then select the name of the encoding in the bar at the bottom of the window.

1. If the message says "another encoding" and some letters or symbols in the file look wrong, select **Reopen with Encoding** and choose the original encoding. For files from Excel, that's usually **Western (Windows 1252)**. Then select the name of the encoding again.

1. Select **Save with Encoding**, then **UTF-8**. Don't choose **UTF-8 with BOM**.

#### test_columns

A column has no name, or has the same name as another column.

Name the column, or delete it if you don't need it.

#### test_rows

A row is blank, or has a different number of cells from the header.

Delete the row if it's blank. Otherwise, look for a missing or extra comma. If a value contains a comma, put double quotes around the value, for example `"Roads, bridges and tunnels"`.

#### test_whitespace

A cell starts or ends with a space or line break.

Delete the space or line break. In a text editor, check for spaces after commas.

### Codelists

These tests are in `tests/test_codelists.py`. They check codelists, which are the CSV files in the `schema` directory that have a `Code` column. They also check that schemas and codelists match.

If a codelist fails any of the tests for [CSV files](#csv-files), fix that first.

#### test_codelist_schema

The codelist breaks the rules for writing codelists.

- "is a required property" means that the codelist needs that column. All codelists need `Code`, `Title` and `Description`.
- "Additional properties are not allowed" means that the column isn't one of those that codelists can have. Check its spelling.
- "is blank" means that the cell needs a value.
- "isn't in the expected format" means that the value doesn't match the pattern for that column. Codes are usually in camelCase, such as `progressReport`.

The rules are in `tests/schema/codelist-schema.json`. It's a copy of version 1.0.0 of the schema from [codelist-schema](https://github.com/OpenDataServices/codelist-schema), which lists the columns that you can use. If your standard uses codes from elsewhere that don't match the pattern, edit the `pattern` for `Code` in the copy.

#### test_unique_codes

A codelist includes the same code more than once.

Delete the repeated row, or change its code.

#### test_codelists_exist

The schema refers to a codelist that doesn't exist.

Check that the `codelist` in the schema matches the name of a CSV file in `schema/codelists`, and that the file has a `Code` column.

#### test_codelists_used

There's a codelist that no schema refers to.

Add `codelist` to the field that should use it, or delete the CSV file if you don't need it.

#### test_enum

The codes in a closed codelist's CSV file are different from the values in the field's `enum`.

Add or remove codes so that the two match. If the codelist is meant to be open, remove `enum` from the field.

### Configuring the checks

By default, you can merge a pull request even if a check fails. To prevent that, import the rules in `.github/rulesets/main.json`. GitHub doesn't copy these settings when you create a repository from a template, so you need to do this once for each repository:

1. In the repository on GitHub, go to **Settings**, then **Rules**, then **Rulesets**.

1. Select **New ruleset**, then **Import a ruleset**, and open your copy of `main.json`.

1. Remove any checks that the project doesn't use. Otherwise, GitHub waits for them to run and blocks every merge.

1. Select **Create**.

The rules apply to the default branch. They also stop anyone from pushing changes straight to it, because the checks need to pass first. The link check isn't included, so that a problem with another website can't stop you from merging.
