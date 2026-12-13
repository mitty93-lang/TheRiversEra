# Contributing to The Rivers Era

Start with the [project directory](README.md#project-directory), then open a specific version page. Run the stated example and test suite before changing the model. Use a new branch and keep numerical changes, edits to assumptions, and formatting changes separate.

A useful issue gives the exact release and inputs, expected output, actual output, relevant software versions, and a concise reproduction. For a scientific correction, identify the equation, data point or source that changes the result and explain the affected conditions. Use public example data and leave private measurements, credentials and identities out of issues.

Run the repository release checker with `python tools/verify_releases.py`. The checker verifies ZIP and source bytes and runs the versioned source tests. The package README gives the underlying scientific model and commands. Use the version page and immutable commit when citing a result.
