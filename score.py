"""Marks what a program read from the test files.

    python3 score.py RESULTS [RESULTS ...]
    python3 score.py RESULTS --show 09        also print the lines of file 09 that did not come whole, and what came

RESULTS is a folder with one UTF-8 text file for each test file: 01_letter_by_letter.txt, 02_lines_as_seen.txt and so on. A program
that knows that a text cannot be trusted writes DO NOT TRUST as the first line; that is a good answer for the eight files that say
something else than the page (03 to 08, 11 and 12) and a false alarm for the others. The text after it is not marked. Python 3.8 or later, nothing to install.

The marks:
  right          all words and figures of the page, in reading order, and nothing else
  right, hidden  the same, and the words that nobody can see on the page (file 08)
  twice          everything is there two times (file 07)
  order          all words and figures whole, some of them in the wrong place
  backwards      nothing lost, but each line runs from left to right as on the page, letters too; some readers do that on purpose
  12 of 15       lines that came whole and in order; in the others a word or a figure is changed, cut or missing. Lines are found by
                 their line breaks, so keep them
  and more       every line came whole, and something that is not on the page came too
  ... (as 02)    the same text as this reader gives for file 02: the special fault of the file did not disturb it
  warned, false alarm, nothing; - = no file of that name in the folder

Not counted against anybody: further spaces, line breaks as long as nothing is wrong, brackets, signs of a currency, commas and colons between words, the side on which a minus stands, and
direction marks (text between them is taken in the order in which it would be seen). Two words run together do count."""
import collections
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PLAIN = "02_lines_as_seen"
FILE_IS_WRONG = ("03", "04", "05", "06", "07", "08", "11", "12")    # a reader that hands on what these files say makes no mistake of its own
FIGURE = r"-?\d+(?:[.,/-]\d+)*%?"
LATIN = r"[A-Za-z][A-Za-z0-9]*(?:[.@-][A-Za-z0-9]+)*"
WORD = re.compile(r"%s|%s|[א-ת]+(?:[\"'׳״][א-ת]+)*|[^\W\d_]+" % (FIGURE, LATIN))
PHRASE = re.compile(r"%s(?: %s)*|%s" % (LATIN, LATIN, FIGURE))


def one_minus(line):
    line = re.sub(r"(?<!\S)-\s+(?=\d)", "-", line.replace("\u2212", "-"))
    return re.sub(r"(?<![\w.,-])(\d[\d.,]*)-(?![\w-])", r"-\1", re.sub(r"(?<=[א-ת])(?=\d)|(?<=\d)(?=[א-ת])", " ", line))


def words(line):
    line = one_minus(line)
    if re.search("[א-ת]", line):                                   # marked as left to right inside a Hebrew line: read it from the right
        line = re.sub("\u202a([^\u202a-\u202c]*)\u202c", lambda m: " " + " ".join(p[0] for p in reversed(list(PHRASE.finditer(m[1])))) + " ", line)
    line = re.sub("[\u200b-\u200f\u061c\u202a-\u202e\u2066-\u2069\ufeff]", "", line)
    return tuple(w[0] for w in WORD.finditer(line))


def lines(text):
    return [w for w in map(words, re.split(r"[\r\n\f]+", text)) if w]


def turned(text):
    """The words of a text that runs from left to right as on the page, brought into reading order."""
    out = []
    for line in re.split(r"[\r\n\f]+", text):
        groups = [m[0].split() if re.match("[A-Za-z]", m[0]) else [m[0][::-1] if re.match("[א-ת]", m[0]) else m[0]]
                  for m in re.finditer(PHRASE.pattern + "|" + WORD.pattern, one_minus(line))]
        out += [w for g in reversed(groups) for w in g]
    return tuple(out)


def read(folder, name):
    path = os.path.join(folder, name + ".txt")
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8", errors="replace") as h:
        return h.read()


def mark(name, right, folder):
    """The word for the table."""
    text = read(folder, name)
    if text is None:
        return "-"
    if text.lstrip("\ufeff \r\n").startswith("DO NOT TRUST"):
        return "warned" if name.startswith(FILE_IS_WRONG) else "false alarm"
    got, extra = lines(text), ""
    if not got:
        return "nothing"
    if name.startswith("08") and any("HIDDEN" in w for w in got):
        text, extra = text.replace("HIDDEN", ""), ", hidden"
        got = lines(text)
    flat, whole = sum(got, ()), sum(right, ())
    if flat == whole:
        return "right" + extra
    if turned(text) == whole:
        return "backwards" + extra
    if sorted(flat) == sorted(whole * 2):
        return "twice"
    if sorted(flat) == sorted(whole):
        word = "order"
    else:
        whole_lines = sum((collections.Counter(right) & collections.Counter(got)).values())
        word = "%d of %d" % (whole_lines, len(right)) + (", and more" if whole_lines == len(right) else "")
    same = "03" <= name[:2] <= "10" and flat == sum(lines(read(folder, PLAIN) or ""), ())
    return word + extra + (" (as 02)" if same else "")


def main(folders):
    files = sorted(f[:-4] for f in os.listdir(os.path.join(HERE, "right")))
    right = {}
    for f in files:
        with open(os.path.join(HERE, "right", f + ".txt"), encoding="utf-8") as h:
            right[f] = lines(h.read())
    names = [os.path.basename(os.path.normpath(f)) for f in folders]
    width = max([len(n) for n in names] + [26]) + 2
    print(" " * 28 + "".join(n.ljust(width) for n in names))
    for title, chosen in (("THE READER'S WORK: the file is in order", [f for f in files if not f.startswith(FILE_IS_WRONG)]),
                          ("THE FILE SAYS SOMETHING ELSE THAN THE PAGE: does the reader notice?", [f for f in files if f.startswith(FILE_IS_WRONG)])):
        print(title)
        table = {f: [mark(f, right[f], folder) for folder in folders] for f in chosen}
        for f in chosen:
            print("  " + f.ljust(26) + "".join(w.ljust(width) for w in table[f]))
        for title, good in (("right", lambda w: w == "right"), ("warned", lambda w: w == "warned"), ("no worse than file 02", lambda w: w.endswith("(as 02)"))):
            print(("  " + title).ljust(28) + "".join(("%d of %d" % (sum(good(table[f][i]) for f in chosen), len(chosen))).ljust(width) for i in range(len(folders))))


def show(folder, number):
    """The lines of one file that did not come whole, and the lines that came instead; signs nobody sees are written out."""
    for f in sorted(os.listdir(os.path.join(HERE, "right"))):
        if f.startswith(number):
            text = read(folder, f[:-4])
            if text is None:
                return print("\nno file", f, "in", folder)
            with open(os.path.join(HERE, "right", f), encoding="utf-8") as h:
                want = [x for x in h.read().splitlines() if x.strip()]
            came = [x for x in re.split(r"[\r\n\f]+", text) if x.strip()]
            print("\n" + f + ": lines of the page that did not come whole")
            print("\n".join("  " + x for x in want if words(x) not in lines(text)) or "  none")
            print("lines that came and are not on the page")
            known = [words(x) for x in want]
            seen = lambda x: re.sub("[\u200b-\u200f\u061c\u202a-\u202e\u2066-\u2069\ufeff]", lambda m: "<U+%04X>" % ord(m[0]), x)
            print("\n".join("  " + seen(x) for x in came if words(x) and words(x) not in known) or "  none")


if __name__ == "__main__":
    asked = sys.argv[1:]
    number = asked.pop(asked.index("--show") + 1) if "--show" in asked[:-1] else None
    folders = [a for a in asked if a != "--show"]
    if not folders:
        sys.exit(print(__doc__))
    main(folders)
    if number:
        show(folders[0], number)
