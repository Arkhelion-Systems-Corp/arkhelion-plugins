# Contributing

Thank you for helping. Ideas and bug reports are the most useful thing
you can send.

## Before you write anything

Never paste health details, names or other private facts into an issue
or pull request. Everything here is public. Describe the problem with
made up words instead.

## Ideas and bugs

Open an issue and pick a form: **Bug** or **Plugin idea**.

## Pull requests

1. Keep each change to one plugin and one job.
2. Every file in a plugin folder must be listed in its
   `PACKAGE_FILES.txt`.
3. Run that plugin's checks from the repository folder:

       python3 -I plugins/PLUGIN/tools/check_package.py
       python3 -I plugins/PLUGIN/tests/test_*.py

4. Both must pass. The same checks run on every pull request.

Plugins stay small on purpose: no network, no hooks, no servers, no
outside packages.

## License

By contributing, you agree your work is shared under the MIT License in
this repository.
