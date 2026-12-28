# Security Policy

Supported version: v0.1.0, the initial public release.

Known limits: suggested names are unvalidated model output. Parent-directory and absolute suggested names moved files outside the chosen folder in verified execution. File previews upload to the model provider verbatim with no warning or redaction, and symlink previews read their target. The older src/file_renamer.py entry point cannot start as committed and has no confirmation step; do not use it.

Report vulnerabilities through the repository issue tracker without sensitive details, or contact the maintainer through his public profile.
