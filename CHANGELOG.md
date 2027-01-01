# Changelog

## [Unreleased]

- Suggested names from the model are now validated before any rename. Only the final path component is kept, so parent-directory, absolute and Windows-style suggestions can no longer move a file outside the chosen folder, and the target is checked inside the folder again before renaming.
- The stem is normalised to lowercase snake_case from the first line of the suggestion, and the original extension is forced back on.
- An empty or extension-only suggestion keeps the original name and is reported as unchanged, instead of hiding the file. An unchanged suggestion no longer gains a numeric suffix.
- Tests grew to 22 checks, covering escape suggestions, empty suggestions, snake_case normalisation and extension forcing.

## [0.1.0] - 2026-12-28

Initial public release, published 2026-12-28.

Repository created: 2026-07-25. First commit committer date: 2021-01-20, which predates repository creation. It is labelled here for honesty, not as the release date.

Sketch scope: dry-run preview, typed confirmation, collision suffixes, extension preservation. Two divergent implementations, unvalidated suggested names escaping the folder, empty suggestions hiding files, metadata-only naming for many types and no undo are the central current limits. See README honest limits.
