# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](http://keepachangelog.com/en/1.0.0/)

## 2026-12-29

### Added

- Add sphinx-autobuild, to rebuild and reload the docs automatically when editing locally
- Add a reusable GitHub Actions workflow to check Markdown formatting with mdformat
- Add a reusable GitHub Actions workflow to check spelling with typos
- Add a reusable GitHub Actions workflow to check that the Sphinx build succeeds without warnings

### Changed

- Update all requirements to latest version, including Sphinx 9 (our own extensions too)
- Switch to Python 3.14. Python 3.13 is now the minimum version
- Set `language` to `en`, as Sphinx warns if it is `None`
- Fix Sphinx build warnings in the example pages
- Build with `dirhtml` on Read the Docs, to match local builds
- Fail the build on Read the Docs if there are any warnings
- Fix the path to the docson viewer in the features page, so that it works with `dirhtml`
- Format Markdown files with mdformat

## 2024-01-26

### Changed

- Remove transifex-client which doesn't work, as the v2 api has been removed
- Update requirements
- Switch to Python 3.10

## 2022-08-04

### Changed

- Update all requirements to latest version (including our own extensions)
