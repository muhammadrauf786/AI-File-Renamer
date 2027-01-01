# AI File Renamer: Messy Filenames to snake_case, Honest Limits

A small Python sketch: scan one folder, read a short preview of each file, ask a model for one clean snake_case name, preview the mapping in a dry run, and rename only after an apply flag plus typed confirmation. Read the limits before pointing it at a real folder.

Write-up with honest limits: https://muhammadrauf.com/ai-file-renamer-messy-filenames/

## Honest scope

- Credit in the safer entry point (src/ai_renamer.py): dry run by default, apply flag plus typed y confirmation, suggestions collected before anything moves so a mid-batch provider failure renames nothing, collision suffixes instead of overwriting, extension forced back on, hidden files skipped, per-file permission errors caught, temperature 0.2. Suggested names are validated as bare snake_case filenames, so a parent-directory or absolute suggestion can no longer move a file outside the chosen folder.
- Two implementations share this repo. The older src/file_renamer.py imports a helper package that is not in the repository and fails on startup, verified. It also has no confirmation step. Use src/ai_renamer.py only.
- Suggested names are now validated in code: only the final path component is kept, the stem is normalised to lowercase snake_case, the original extension is forced back on, and the resolved target is checked inside the chosen folder before renaming. The older src/file_renamer.py still has none of this, which is another reason to use src/ai_renamer.py only.
- An empty or extension-only suggestion now keeps the original name and is reported as unchanged, instead of hiding the file. Spaces, capitals and a multi-line suggestion are normalised to snake_case from the first line. A reserved device name is still not specially handled. An unchanged suggestion no longer gains a numeric suffix.
- Content-aware is uneven: text, markdown, CSV and Python files give the first 400 characters, JSON and log files get a binary stub, photographs and PDFs are named from filename, type and size alone, verified. Previews upload verbatim with no warning or redaction, and symlink previews read their target, verified.
- System files such as Thumbs.db and desktop.ini are not skipped, verified. Any path containing a skipped directory name is skipped entirely, verified. Scanning is top-level only, confirmation is all-or-nothing, end of input crashes, and there is no undo log.
- Existing MIT licence kept unchanged.

## Installation

```bash
git clone https://github.com/muhammadrauf786/AI-File-Renamer.git
cd AI-File-Renamer
pip install -r requirements.txt
python src/ai_renamer.py --path /path/to/folder
```

Set OPENAI_API_KEY in the environment or a local .env file. File previews are uploaded to the model provider verbatim, so confirm your data policy allows it. Start with the dry run and read every suggested name before applying.

## Testing

Checked 28 December 2026. All five Python files compile. Behaviour exercised in temporary folders with invented files and stubbed model and environment libraries: README command failing on a missing helper package, parent-directory and absolute suggested names escaping the folder, empty suggestion producing a hidden extension-only name, unchanged suggestion gaining a suffix, duplicate suggestions suffixing in sequence, provider failure mid-batch renaming nothing, end of input crashing, JSON and log binary stubs, system files not skipped, non-recursive scanning, symlink preview reading its target. The suite was not run as a suite because pytest, the model library and the environment library are not installed in the check environment. No live model call was made and no real folder was renamed. On 1 January 2027 all 22 tests in tests/test_ai_renamer.py passed with the model, environment and pytest libraries stubbed, including new checks that parent-directory, absolute and Windows-style suggestions stay inside the folder and empty suggestions leave the file unchanged.

## Build order

1. Keep one implementation and point README and tests at it.
2. Reserved device names and symlink preview handling.
3. Done 1 January 2027: suggested names validated as bare snake_case filenames, resolved target checked inside the chosen folder, empty reported as unchanged, identical treated as already clean.
4. Bounded previews, JSON and logs as text, metadata guesses labelled, upload warning.
5. Rename map with undo, per-file decisions, explicit recursion.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Keep honest limits explicit in any change.

## License

MIT, see [LICENSE](LICENSE).
