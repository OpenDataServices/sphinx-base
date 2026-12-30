# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](http://keepachangelog.com/en/1.0.0/)

## 2026-12-29

### Added

- Add sphinx-autobuild, to rebuild and reload the docs automatically when editing locally
- Add GitHub Actions workflows to check:
  - Markdown formatting
  - spelling
  - Sphinx build failures and warnings
  - external links
  - Python code
  - JSON files
  - JSON Schema files
  - CSV files
  - codelists, and whether schemas match them
- Add `requirements-dev.txt`, for the tools needed to run the checks locally
- Add a GitHub ruleset to require the checks to pass before merging

### Changed

- Update all requirements to latest version, including Sphinx 9 (our own extensions too)
- Switch to Python 3.14. Python 3.13 is now the minimum version
- Set `language` to `en`, as Sphinx warns if it is `None`
- Fix Sphinx build warnings in the example pages
- Build with `dirhtml` on Read the Docs, to match local builds
- Fail the build on Read the Docs if there are any warnings
- Fix the path to the docson viewer in the features page, so that it works with `dirhtml`
- Format Markdown files with mdformat
- Format Python files with black
- Move the example schema to the `schema` directory, replace its contents with a more realistic example, and add example codelists

## 2024-01-26

### Changed

- Remove transifex-client which doesn't work, as the v2 api has been removed
- Update requirements
- Switch to Python 3.10

## 2022-08-04

### Changed

- Update all requirements to latest version (including our own extensions)
