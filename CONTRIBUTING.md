# Contributing to speedtest-cli

Use the [fork's issue tracker](https://github.com/martinbezecny/speedtest-cli/issues)
to report a bug. Include the command, expected behavior, actual output,
operating system and the output of `python3 speedtest.py --version`.
Remove IP addresses, location details and other private information from logs.

## Making a change

1. Create a topic branch from the latest `master` of `martinbezecny/speedtest-cli`.
2. Add a regression test for the behavior you want to change.
3. Keep runtime dependencies within the Python standard library.
4. Run the tests and check the diff before committing.

```bash
python3 -W error -m unittest discover -s tests -v
git diff --check
```

The tests use a local HTTP server. Keep live bandwidth tests out of CI.

Open a pull request against [this fork's master branch](https://github.com/martinbezecny/speedtest-cli/pulls).
Describe the behavior change and how you tested it. GitHub Actions runs the
suite on Python 3.10 through 3.14 and checks both installed commands.
