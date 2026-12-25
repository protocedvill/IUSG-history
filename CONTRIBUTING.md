# Contributing

You do not need to know how to code. A missing record is the most useful thing you can bring.

## Report a mistake

Open an issue with:

- the page or section where you saw it
- what it says, and what it should say
- how you know: a link, a document or a scan

## Share a missing record

[COVERAGE.md](COVERAGE.md) lists the gaps. Old bylaws, minutes, bills, budgets and court opinions are all wanted, above all from 2010 to 2019.

Open an issue that says what the record is, its date and where it came from. A link is best. For paper, photograph every page in order, and the folder label too.

**Issues are public.** Before you attach anything:

- cover phone numbers, email addresses, student ID numbers and signatures
- leave out student conduct files and other private education records
- if you are not sure, describe the record and do not attach it

## Suggest a story

Open an issue with the idea and at least one record or news article that backs it up.

## Change the code or the site

1. Fork the repository and make a branch.
2. Do not edit these by hand, because the scripts write them: `constitution/`, `bylaws/`, `bills/`, `cases/`, `COVERAGE.md`, `stories/`, `records/`, `laws/`, `robots.txt`, `sitemap.xml`, `viewer/data.js` and `viewer/archive.js`. Change `data/` or `tools/` instead, or open an issue.
3. The site itself, stories included, is `index.html`. Open it in a browser to see your change. After changing a story or the text of a law, run `node tools/story_pages.js`, which writes the pages in `stories/`, `records/` and `laws/`.
4. Check the pages with `node tools/test_viewer.js a`. The other parts are `b`, `c`, `d`, `l`, `m`, `o` and `r`. Each should end in `bad 0`.
5. Open a pull request that says what changed and why.

A full rebuild needs the original files, which are too large to keep here. If your change needs one, say so in the pull request. [How this was built](docs/how-it-was-built.md#rebuilding) has the steps.

## House rules

- Every claim needs a source. If something is a guess, say so. If it is not known, leave the gap.
- Write plainly, for someone who has never heard of IUSG.
- On disputed subjects, report what each side said and take neither.
- Use last names. Do not add personal details that the record does not need.
- Link to news stories and do not copy them. Only add photos whose license allows it, with a credit.
- Never use IU or IUSG logos, seals or marks. This is not an official site.

By contributing, you agree that your work is shared under the licenses in [LICENSE](LICENSE) and [LICENSE-CONTENT.md](LICENSE-CONTENT.md).
