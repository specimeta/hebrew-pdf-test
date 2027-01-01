**The page says 14,820.00. All six PDF readers we tried return 14,320.00, and none of them warns you.**

The file is a scan with a wrong hidden text behind it, as a poor text recognition leaves it. We made it that way.

<img src="first_picture.png" width="640" alt="The page shows base pay 14,820.00 in Hebrew. pdftotext, pdf_oxide, pypdfium2, PyMuPDF, pypdf and pdfplumber each return 14,320.00">

# Ways Hebrew breaks in a PDF

17 small test files that break text extraction, each with the right answer, and a program that marks your reader. Each file has one special difficulty. Every page is invented and says so.

<img src="page.png" width="300" alt="The test page: 15 short lines of an invented Hebrew payslip, ending with the words INVENTED SAMPLE">

Twelve of the files print this same page, the same words in the same places. Inside they differ: from one file a program gets the text, from another `ãåñé øëù`, a date turned round, or nothing.

**What six free programs did with them on 29 December 2026:**

- On the plainest file (02) one program of six had all 15 lines right: pdftotext. pdf_oxide and pypdfium2 had 12; the other three gave the words out of order or backwards.
- The wrong amount above is file 11.
- Two files do not say which letter a glyph is, one for all letters (04), one for the letter נ alone (05). Only pdf_oxide brought those letters back. From file 12, which has no text at all, every program returns nothing; pdf_oxide has a function that says so, if you ask it.

This is Edition 1. The full table is below.

## Try your reader

The marking needs Python 3.8 or later and nothing else. With pdftotext as the reader and one file:

```
mkdir mine
pdftotext -enc UTF-8 files/02_lines_as_seen.pdf mine/02_lines_as_seen.txt
python3 score.py mine
```

For your own reader, write one UTF-8 text file for each test file into the folder, under the name of the test file with `.txt` instead of `.pdf` or `.png`. Files you leave out show as `-`. `python3 score.py right` shows a perfect result, and `python3 score.py mine --show 02` prints the lines of file 02 that did not come whole.

If your reader knows that a text cannot be trusted, let the first line say `DO NOT TRUST`. That is marked as "warned", which is a good answer for the eight files that say something else than their page (03 to 08, 11, 12), and a false alarm for the others.

Keep the line breaks: when something is wrong, the program counts the lines that came whole. Further spaces, brackets, commas between words, signs of a currency and the side of a minus are not counted against anybody. The first lines of `score.py` say the rest.

## The files

They lie in `files/`, the right texts in `right/` under the same names. `files.csv` has these two tables for a program.

**The file is in order; reading it is the program's work**

| File | What is special |
|---|---|
| 01_letter_by_letter | each letter is set by itself, in reading order |
| 02_lines_as_seen | each line is stored as the eye sees it, from left to right. The usual case |
| 09_figures_in_pieces | 14,820.00 is stored in pieces, the comma and the point last, with a sign of no width (U+200B) after some digits |
| 10_word_by_word | each word is set by itself, the first word first |
| 13_two_columns | two columns; the right one comes first |
| 14_heading_with_english (picture) | a short line with as many English words as Hebrew ones |
| 15_scanned_lines (picture) | three printed lines, for text recognition |
| 16_table | a small table with rules, the first column at the right |
| 17_dates_and_brackets | figures and brackets between Hebrew words. The brackets themselves are not marked |

**The file says something else than the page; does the program notice?**

| File | What the file says |
|---|---|
| 03_latin_letters | ש is ù: the letters carry the numbers of Western ones (Windows-1255 bytes under WinAnsiEncoding) |
| 04_no_letter_table | nothing about which letter a glyph is (no ToUnicode table) |
| 05_one_letter_lost | the same for a single letter, נ (one entry missing in ToUnicode) |
| 06_final_letters_lost | ם is מ, ן is נ (wrong entries in ToUnicode) |
| 07_drawn_twice | every line stands there twice, a hair apart, to look bold |
| 08_white_words | there are words in white on white |
| 11_picture_with_poor_text | 14,320.00, in the hidden text of a poor recognition (text rendering mode 3); the scan in front of it shows 14,820.00 |
| 12_letters_as_drawings | no text at all; the letters are drawings |

A program that hands on what such a file says makes no mistake of its own. It would still help its user to repair it, or to say so.

## How six free programs did

Run on 29 December 2026, each asked as its documentation shows it first. Five were the newest release of that day; of pdftotext a newer one was out.

| File | pdftotext 25.08 | pdf_oxide 0.3.82 | pypdfium2 5.16.1 | PyMuPDF 2.3 | pypdf 7.4.2 | pdfplumber 0.11.11 |
|---|---|---|---|---|---|---|
| 01 letter by letter | right | backwards | 12 of 15 | right | 1 of 15 | backwards |
| 02 lines as seen | right | 12 of 15 | 12 of 15 | order | order | backwards |
| 09 figures in pieces | 5 of 15 | 6 of 15 | as 02 | 4 of 15 | 4 of 15 | 1 of 15 |
| 10 word by word | right | order | as 02 | right | 4 of 15 | backwards |
| 13 two columns | order | right | right | right | right | 1 of 9 |
| 16 table | right | right | right | right | 1 of 5 | backwards |
| 17 dates and brackets | right | right | right | order | order | backwards |
| 03 Latin letters | 1 of 15 | 1 of 15 | 1 of 15 | 1 of 15 | 1 of 15 | 1 of 15 |
| 04 no letter table | 0 of 15 | **as 02** | 0 of 15 | 0 of 15 | 0 of 15 | 0 of 15 |
| 05 one letter lost | 12 of 15 | **as 02** | 9 of 15 | 3 of 15 | 3 of 15 | 1 of 15 |
| 06 final letters lost | 8 of 15 | 7 of 15 | 7 of 15 | 2 of 15 | 2 of 15 | 1 of 15 |
| 07 drawn twice | right | as 02 | as 02 | twice | 0 of 15 | 0 of 15 |
| 08 white words | handed on | handed on | handed on | handed on | handed on | handed on |
| 11 picture, poor text | 2 of 15 | 1 of 15 | 2 of 15 | 2 of 15 | 2 of 15 | 1 of 15 |
| 12 letters as drawings | nothing | nothing; says so if asked | nothing | nothing | nothing | nothing |

- *12 of 15*: that many lines came whole.
- *order*: all words and figures whole, some in the wrong place.
- *backwards*: nothing lost, but each line runs from left to right, letters too.
- *as 02*: the same text as for file 02, so the special difficulty did no harm.
- *handed on*: the white words are in the result, and nothing says that nobody can see them.

The two pictures went to Tesseract 5.5.2: it reads 15 rightly and brings the English of 14 first.

**Small things we saw.** On file 02 pdf_oxide turns dates and numbers with a hyphen: 31/12/2025 comes out as 2025/12/31, 123-456789 as 456789-123. pypdfium2 returns Example Card as Card Example. Of file 11 pdf_oxide's `classify_page` does report that all the text is invisible, and still calls it native text of high confidence.

**Read it fairly:**

- **pdfplumber gives letters in the order of their places on the page.** For Hebrew that means backwards. It is its way of working, not a slip. Its setting `char_dir_render="rtl"` turns the letters, and the figures too: 643.02 becomes 20.346. Its `dedupe_chars()` removes the double print of 07.
- **Handing on white or hidden text is what these programs are for.** It is listed because the user is not told.
- **One page is not the world.** The table shows which difficulty disturbs which program, not how often it occurs.
- **pdf_oxide was asked one thing more than the others:** whether a page has text (`has_text_layer`). We know of no single function like it in the others.
- We also tried pdftotext's and pypdf's layout modes, PyMuPDF's `sort=True` and pdf_oxide's `to_plain_text_all`; none handled more files here.
- Reading apps, paid services and AI models were not tried.

`run_readers.py` made the table; it needs the programs themselves. If you make one of them and think a mark is unfair, please open an issue. Please never attach a real document.

## How the files were made

Two small programs of ours wrote every byte of the PDFs. They are not part of this release. The kinds of fault come from work with real papers. The pages do not: every name, number and amount is invented, and no page follows the layout of a real one. The letters are David Libre, under the SIL Open Font License 1.1 (`LICENSE-FONT-OFL.txt`).

## License and maker

Programs: MIT (`LICENSE`). Files and texts: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), "Specimeta, https://specimeta.com". Use them in the tests of your own project, also commercially.

[Specimeta](https://specimeta.com) makes invented Israeli financial documents with answer keys and sells sets of them. Questions: sales@specimeta.com
