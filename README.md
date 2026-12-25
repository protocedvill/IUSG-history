# IUSG legal history

How the laws of the Indiana University Student Government came to say what they say. This repository holds the Constitution, Bylaws and Standing Rules with every change we could trace, plus bills, court cases, minutes and budgets. The oldest records are from 1973.

**To browse it,** go to https://iusg.lou.blue/, or download this repository and open `index.html` in a web browser.

> This is an unofficial reconstruction, not a publication of IUSG or Indiana University. For the law in force, use [the official copies](https://iustudentgovernment.indiana.edu/).

## What is here

| | |
|---|---|
| `constitution/`, `bylaws/` | The current text, one file per section |
| `standing-rules.md`, `judicial-standing-rules.md` | The rules of Congress and of the courts |
| `bills/` | Bills and resolutions, one folder each, by term |
| `cases/` | Court cases, election complaints and advisory opinions |
| `index.html`, `viewer/` | The website, and the data and images it loads |
| `stories/`, `records/`, `laws/` | Pages for search engines and shared links, made from `index.html` |
| `data/`, `tools/` | The collected records, and the scripts that build everything |
| [COVERAGE.md](COVERAGE.md) | What is complete, what has errors and what is missing |

## Reading the law with git

Most acts that changed the law are commits of their own, dated to the day of the act.

    git log -- bylaws/title-4/article-6/4-6-4.md        # every act that touched a section
    git log -p -- bills/2026/CB-1006                    # how a bill was modified
    git diff byl-2025-04-03 byl-2026-02-06 -- bylaws    # compare two official copies
    git tag                                             # all official copies, by date

## How far to trust it

The records have gaps, the largest between 2010 and 2019. Many older papers were read from scans by software, so expect some misread words. Where a change or its wording had to be worked out, the site says so.

[How this was built](docs/how-it-was-built.md) explains the sources, the method and its limits.

## Contributing

Missing records and corrections are very welcome. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

The code is under the [MIT License](LICENSE). Our own writing and data are under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The original records and most photos belong to others. [LICENSE-CONTENT.md](LICENSE-CONTENT.md) has the details.
