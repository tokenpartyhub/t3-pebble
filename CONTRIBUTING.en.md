**English** · [简体中文](CONTRIBUTING.md)

# Contributing to T3 Pebble

We welcome hardware builds and short accounts of real use. [Report a problem or a test result](https://github.com/tokenpartyhub/t3-pebble/issues/new).

## Three ways to help

- **Use T3 Code?** Describe a time when an agent waited before you noticed. How did you find out and return to the task? Please leave out the actual conversation.
- **Have a Mac?** Follow the [companion guide](COMPANION.en.md) in a test project. Include macOS, Python and T3 CLI versions. Check that questions match their sessions and clear after you answer on the computer. Keep the default read-only mode.
- **Have a board or printer?** Start with the [wired prototype](hardware/first-print/README.en.md). Distinguish paper checks, slicing, printing, assembly and powered tests. Include board and screen revisions, measurements, printer, material and deviations. Verify fit before touching the flex routing or power system.

Remove tokens, keys, conversations, client data, serial numbers, LAN addresses and local paths before posting. Never upload the T3 database, full logs or personal slicer profiles.

## Submit a change

1. Branch from `main`. Keep each pull request focused on one issue. Include reproduction steps, changes and what you actually verified.
2. Run `python3 -m unittest discover -s tests` from the repository root. See [build and verification](README.md#build-and-verify) for display and board tests. With Playwright and Chromium installed run `node tests/demo.cjs`. Set `CHROMIUM_PATH` for a local browser. Check keyboard operation and both languages.
3. For case changes keep the parametric source, date the revision, specify affected versions and check exported solids and interference. Distinguish measurements from assumptions.

The software uses [MIT](LICENSE). Original enclosure designs use [CERN-OHL-P-2.0](case/LICENSE). See the [notice](case/NOTICE). Submit only work you can license accordingly and retain third-party notices.
