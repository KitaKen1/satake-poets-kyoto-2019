# Reproduction notes

The [Japanese account](../README.ja.md) and [English account](../README.md) distinguish the paintings register, the Agency’s changing list numbers, and the museum’s checklist. The [key](works.csv) joins the two proposed matches. Neither catalogue row gives a national designation number. The script tests the internal consistency of the proposed cross-references. It cannot authenticate a painting or determine custody.

## Offline check

From the directory containing both READMEs, run the following with Python 3.9 or later. This check uses the standard library.

```sh
python3 evidence/verify.py
```

[The manifest](files.csv) labels local source files as archive. The public bundle contains the scripts, tables, photographs from the Agency’s 2018 report and eight cited PDF excerpts. Whole source documents, two saved browser views and the original Japan Search responses remain in the research folder. [The source table](sources.csv) lists public links and local filenames. Hashes describe the exact files used here. Websites and search results can change.

## Recompute from the local archive

The full check uses PyMuPDF 1.26.5, Pillow 11.3.0, NumPy 2.0.2 and SciPy 1.13.1. From the same directory run

```sh
python3 evidence/verify.py ../sources
```

This verifies the archive and regenerates data in a temporary directory. To inspect separate outputs, use a new output directory.

```sh
python3 evidence/satake.py ../sources/kyoto-list.pdf recomputed
python3 evidence/measure.py ../sources/ishikawa-screen.png ../sources/kyoto-screen.png recomputed/positions.csv
python3 evidence/extract.py ../sources recomputed
```

## Reading the results

- **Search.** The two [Japan Search queries](satake-query.csv) returned 26 and 8 records from Cultural Heritage Online. Filter the titles for 佐竹本三十六歌仙 or both 三十六歌仙切 and 佐竹家伝来, and deduplicate by item ID. The resulting [32 records](designations.csv) are the comparison set. The matching script recognizes named variants explicitly and checks the full name inside parentheses. It requires a single candidate per marked entry, failing if this condition is violated.
- **Checklist.** The script reads PDF page 2, checks copy numbers 36 and 73 and extracts 31 entries with separate calligraphy and painting credits. The set includes the Sumiyoshi deity. A blank designation field is recorded as such. The [results](satake-31.csv) describe documentary matches within the sample.
- **Photographs.** The Agency files match the embedded RGB pixels on PDF pages 6 and 7 of both its 2018 and 2019 reports. The other images are saved browser views. The Kyoto view shows Sosei in the enlarged viewer. The Ishikawa view shows Asatada, the upper of two works. It cannot serve as the Kyoto exhibition photograph.
- **Coordinates.** Each [position row](positions.csv) gives the Agency rectangle followed by the comparison rectangle, in pixels from the upper left as x, y, width, height. Visually chosen paper boundaries exclude most of the mounting. The script subtracts grayscale values from a blurred background, retains positive differences, averages over the middle 87% of the height, then smooths along the horizontal axis. Only peaks to the right of 77% for Sosei and 65% for Asatada are counted. Peak separation is at least about 4.5% of paper width. Positions are rounded to tenths before subtraction. Similar layouts, copies, rescaling and the choice of boundaries limit the inference.
- **Excerpts.** [Regions](regions.csv) uses one-based PDF page numbers and coordinates in points from the upper left. The checklist header and two entries are separate crops. Figures 1 and 2 pair the Agency images with two excerpts from Kyoto National Museum’s bulletin no. 204. Page 3 shows Sosei with the original caption. Page 5 lists the confirmed works, including Asatada. Figure 5b uses the upper image published by Ishikawa Prefecture, separately from the Kyoto records. Red type marks works confirmed for the exhibition as of August 2019. The values in the width comparison come from published descriptions, independently of these crops.

The next check for Asatada is the mounted photograph and measurements for no. 59 in the [printed catalogue](https://ci.nii.ac.jp/ncid/BB2908202X). Only its bibliographic record was consulted.

## Wayback Machine

[Eight dated captures](wayback.csv) document the records in Appendix D. Each replay used the original response mode (`id_`). The recorded UTC timestamp was checked against the Memento-Datetime header and the corresponding Internet Archive CDX entry. The CDX field is the archive’s Base32-encoded SHA-1 content digest. The CSV also records the byte count and SHA-256 of the retrieved content after HTTP decompression.

For the July 2019 Agency list, the Kyoto checklist and bulletin, the archived responses were compared directly with the corresponding source PDFs. Each pair was identical, so one local file serves both. The 2015 Agency PDF comes from the archive itself. The four saved HTML responses are stored as text under `sources/wayback/`. Only the stated entries were compared across page versions. A capture date establishes what was online by that date without identifying the publication date or present owner.

The offline check validates the timestamps in the replay URLs and the manifest references. With the archive directory supplied it also verifies the stored files against both digests and checks the relevant text of each HTML capture.
