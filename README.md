# IUSG legal history

A git history of the IUSG Constitution, Bylaws, Standing Rules, and the bills that changed them.

**To browse:** go to https://protocedvill.github.io/IUSG-history/, or download this repository and open `viewer/index.html` in a web browser.

This is an unofficial reconstruction, not a publication of IUSG or Indiana University. For the law in force, use the official copies at https://iustudentgovernment.indiana.edu/.

## Layout

- `constitution/`, `bylaws/`: one file per section, with its amendment history and the credit line as printed
- `bills/<term>/<bill>/bill.md`: one file per bill, committed again for each saved version (introduced, reported, enrolled); filed amendments sit beside it. `[-text-]` is struck and `{+text+}` is inserted in the bill's own markup.
- `data/executive-orders.json`, `data/proclamations.json`: the Executive Register from the IUSG website, read by `tools/executive_register.py`
- `data/binder-papers.json`, `data/executive-orders-binders.json`: bills and copies of orders inside meeting binders, read by `tools/binder_papers.py`
- `judicial-standing-rules.md`: the standing rules of the courts, as whole copies since June 2025. `tools/court_rules.py` reads the copies and the viewer compares them section by section
- `standing-rules.md`, `election-code.md`: whole-document snapshots; the second is no longer in the current tree, because the code has ended (the Election Code from 1990 until it ended: superseded on February 23, 2021, last parts repealed on January 1, 2022). The viewer shows the Standing Rules clause by clause since October 2021; the copies carry no history notes, so `tools/rules.py` matches each change to the resolution that has its words, and changes no resolution explains are marked
- Older rules of the courts (1997, 2004, 2010, 2011 and 2024-25) are shown in the viewer as whole documents. Those of 2004 to 2011, and many papers in the cases of 1996 to 2011, come from the Supreme Court's old website, as kept by the Internet Archive (`sources/wayback-court/`).
- Papers in `sources/onedrive/` come from the public record folders that the IUSG website links to. They gave the seven acts of summer 2022 (`tools/acts_2021.py`), C.B. 1003 of 2023 (IUSG.20-23-3; an unsigned print) and the rules resolution of December 6, 2021.
- `cases/<docket>/`: court cases, election complaints and advisory opinions. `case.md` has the outcome, date and provisions cited; the filings and rulings sit beside it.
- Records of 1973 to 2010 sit in the same places. The old constitutions and bylaws are earlier commits of `constitution/` and `bylaws/`, one file per section. Resolutions on the constitution, bylaws and election rules are in `bills/<term>/<number>/scan.md`. All were read by software from scans in IU Digital Collections (collection C234), except the 1973 constitution, which was typed out. The viewer also lists the collection's other resolutions (Bills and Acts tab) and its minutes and files (Minutes tab), with the text of those read so far.
- `data/finances.json`: the yearly budgets since 1981-82, copied by hand from the resolutions and acts named beside each year, with the student newspaper and IU's Official Budget books (accounts 2321238 and 2321240) for the years and Funding Board figures that no record gives. `tools/finances.py` checks that the lines add up to each printed total
- `COVERAGE.md`: what is complete, has errors, or is missing
- `tools/`, `data/`: how it was built, and the source list with checksums

## Useful commands

    git log -- bylaws/title-4/article-6/4-6-4.md        # every act that touched a section
    git log -p -- bills/2026/CB-1006                     # how a bill was modified
    git diff byl-2025-04-03 byl-2026-02-06 -- bylaws     # compare two official copies
    git tag                                              # official copies, by date

## How changes are assigned to acts

Each section of the official Bylaws ends with a credit naming the acts that added, amended or repealed it. Two official copies are compared, and each changed section is assigned to the act newly credited there.

- **Credited:** the printed credit names the act.
- **Inferred:** no credit, but a bill from the period names the section, or renames an office throughout the Bylaws and the change is only that renaming. Marked as inferred everywhere.
- **No act identified:** the change appears only in a checkpoint commit.
- **From the ratified resolution:** a constitutional change the official history notes leave out, taken from the resolution itself.
- **Wording from the act:** no official copy survives from that time, so the wording comes from the enrolled act's own text. Marked in the file.
- **Wording from a bill that is not the enrolled act:** only a reported or last draft was found, so the wording may differ from what passed. Marked in the viewer.
- **Wording pieced together:** the act rewrote one subdivision; that part was put into the previous official copy. Used for two sections.
- **Text not recovered:** an act is known to have changed the section, but its wording then is not in the sources used. The file says so; nothing is guessed.

If several acts changed a section between two copies, the surviving wording is placed at the last one.

Author date is the date credited to the act. Commit date is when the change entered the official copy, so it can be later. Commit authors are placeholders, not people. The constitution starts from the text printed in April 2020, before that year's amendments.

## Court cases

The viewer's Cases tab shows each case with the provisions it cites, worded as they stood on the decision date, and opens the whole Bylaws or Constitution as of that date.

- Most decisions carry no date. Each case says whether its date is stated, taken from the file, or the last date the decision mentions. In the last case the real date is that day or later.
- Provisions are linked where a document cites them by number. "Cited by the parties" means the Court did not cite them itself.
- Before November 23, 2020 the Bylaws open as whole old copies, not section by section. The Constitution goes back section by section to the 2002 text.
- Cases labelled SC have no docket number on file. Most are rulings of 1993 to 2001 known only from minutes and resolutions; four rulings of 1996 and 1997 are there in full. Numbers such as EC-2003-1 are ours too. News reports are linked, not copied.
- The same details are removed from the minutes and resolutions of 1973 to 2010. Folders of letters, newspaper stories and working papers are listed with a link to the archive, but their text is not included.
- E-mail addresses, phone numbers and IP addresses are removed from the text. Photos, receipts, recordings and other exhibits are not included, apart from a few photos of the bridges shown in Selected Stories. Names are kept as filed, including in allegations that were rejected, as they are public record. Every case carries a notice of what was removed, with links to the originals and to the public records request forms.

## Limits

- The first official bylaws copy is marked May 15, 2024, but lacks the act of May 13, 2024, so it is dated May 12. Before that, wording comes from the acts and bills themselves or is marked as not recovered.
- 2008-10 acts come from the Recorder's retyped volumes. The other 2008-09 resolutions come from the archive's single files.
- Student votes on the constitution are not in the IUSA records for most years. `tools/fetch_ids.py` finds pages of the Indiana Daily Student, scanned to March 1990; the paper's own site starts in August 2000. The votes of 1973, 1975, 1984 and 1989 and the full 1973 constitution (`data/constitution-1973.txt`) come from there. The votes of 1994, 1996 and 1997 fall in the years that are not online.
- Between 2010 and 2019 there are gaps. The old IUSA website, kept by the Internet Archive, has bylaws of 2014 to 2017, election codes of 2014, 2015 and 2016, 26 resolutions of 2014 and 11 of 2016-17 (`tools/ia_read.py`). The headings call the bylaws “proposed”, and no vote on them is on file. Its pages also give budgets for 2012-13, 2014-15 and 2017-18, and dead links to records on Google Drive and Box (listed in COVERAGE.md). The bylaws that Congress adopted on April 13, 2010, seven sets of minutes of 2009 and 2010 and three resolutions of 2010 come from Scribd, where IUSA posted them (`tools/scribd_read.py`). One more resolution (13-14-12) was filed with Bloomington Faculty Council papers. Seven resolutions from 1992-95 have texts; others from those years are listed in COVERAGE.md. IU Digital Collections has many more resolutions and minutes of 1973 to 2010; those that changed the law are listed among the acts, but their changes are not tied to individual provisions.
- 92 measures of 2010 to 2017 are known only from articles in the Indiana Daily Student (`tools/news_measures.py`). They show the meeting, the outcome and a link, with titles and summaries of our own.
- The 2019-20 volume leaves out most appointments. `tools/gdrive_bills.py` adds them, with their old bill numbers, from the Google Drive of Congress kept by the Internet Archive.
- `tools/ia_queue.py` downloads files from the Internet Archive one at a time and can be stopped and started again. `ia_queue.py status` shows what is left.
- `tools/analysis.py` works out the numbers on the Data Analysis page (attendance, votes, outcomes, subjects, speed) and writes `data/analysis.json`. It reads the viewer files, so run it after `tools/rebuild.py`, then run `tools/rebuild.py` again.
- `tools/reports.py` adds reports and public statements of student government (the VOICE reports, end-of-year reports and others) to the Minutes tab. Run it before `tools/modern_minutes.py`.
- Many 2021-24 bills come from the IUSG SharePoint archive, which anyone with an IU account can open.
- Changes to single sections are tracked from the 2002 constitution on; before it there are whole copies of 1973, 1991 and 1994. The next copy after 2002 is from October 2019, so changes between those dates are known only by comparing the two. IUSA’s own posting of October 2010 (scribd.com/document/38924843) still has the wording of 2002. Bylaws changes are tracked from April 2020; before that there are whole copies of 1977, 1991 (two), 1993, 1995, 2003, 2010 and 2014 to 2017.
- Two copies of the Constitution from the old website, of April 27, 2020 and January 22, 2021, agree with the rebuilt text almost word for word. Two differences matter: both copies keep “assistants to the President” in art. III, § 4, where the act of April 2020 has “student advisors”, and the 2021 copy already says “Student Body Congress” throughout. The Bylaws of summer 2020 are a whole copy, shown for dates from April 27 to November 22, 2020.
- `bills/2020-21` and `bills/2019-20` also hold proclamations. Some 2019-20 acts print only a month or season; those are dated to the 1st.
- Three amendments to the 2002 constitution are on record (03-11-28, passed 32-0-0; 09-3-13, failed 23-13, or 24-13 by the Daily Student; 09-10-33, passed unanimously). None of them appears in the copy of October 2019, so the two that passed Congress were probably never ratified by the students.
- Automatic list numbers in the Word files are not always carried over.
- Pub. L. 26-07 (Election Code Reform Act of 2026) takes effect January 1, 2027. The official copy saved on December 23, 2026 already contains it as tracked changes, which are read here as made.
- When the Recorder changes the text without a new act, the reason is given where one is known: a heading (not law under R.B. § 1-1-4(c)), a renaming that an act orders throughout the Bylaws, a correction towards the enacted wording, or a misspelling. Anything else is listed as unexplained.
- A few versions are put together from other documents, such as the bill that struck the old text. Each says so where it is shown.
- This is a research reconstruction, not an official copy.

## Rebuilding

`tools/acts_2020.py` (needs `pymupdf`) extracts the 2019-21 acts and bills into `data/`; its results are kept, so it rarely needs rerunning. `tools/bills_pdf.py` (also `pymupdf`) does the same for the 2021-24 bills and for later acts that exist only as PDF. `tools/papers.py` does it for single resolutions and scans (1992-95, 2008-09, 2013, 2022-23). `data/journal-2022-23.json` was read from the scanned Congress journal and corrected by hand. `tools/fetch_iudc.py` lists and downloads the older records (slowly, as the site asks) and `tools/iudc_read.py` turns them into `data/iudc.json` and `viewer/archive.js`. `tools/modern_minutes.py` then adds the minutes from 2008 on to `viewer/archive.js`; run it again whenever `tools/iudc_read.py` has run. `data/minutes.json` holds votes, floor amendments and outcomes copied from the minutes by hand. `tools/check.sh` rebuilds and runs every check. `tools/fetch_iu_archive.py` downloads anything new from IU Institutional Memory, and `tools/cases.py` builds `data/cases.json`. `node tools/test_viewer.js a` (also `l`, `b`, `d`, `c`, `r`, `o`, `m`) renders every viewer page as a check.

`python3 tools/rebuild.py` writes a fresh history to the branch `rebuild` and moves the checkpoint tags. `python3 tools/verify.py` compares each tagged copy with LibreOffice's own text export. Both need `sources/`, which is not tracked (about 1 GB unpacked).
