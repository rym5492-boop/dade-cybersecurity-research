# Archiving a release on Zenodo (DOI)

Zenodo archives a copy of a GitHub release and gives it a DOI that cannot be changed afterwards. The
metadata are read from `.zenodo.json` in the repository root.

For every new release, run `python src/04_revision/unsw_labels.py check --data <path to UNSW_NB15_testing-set.csv>`
first: it must report that no UNSW-NB15 label is found outside the 30 scenario categories and the one training label
pinned in `results/unsw_labels_manifest.json` (it scans `results/`, `data/`, `docs/` and the top-level text files by
field names and by values, and with `--data` also compares arrays and the 200-flow sample with the dataset; it does
not look at figures, PDF files or the git history, and its other limits are listed in its docstring). If it finds one,
run `python src/04_revision/unsw_labels.py strip` and commit the result. Before tagging, set the release name as the
version in `.zenodo.json` (Zenodo takes its version label from it) and in `CITATION.cff` (with `date-released`).

The first release was archived as follows:

1. Sign in at https://zenodo.org with the GitHub account that owns this repository.
2. Open the account menu, choose GitHub, press Sync now, and switch this repository on.
3. On GitHub, create a release from `main` (Releases, Draft a new release; tag `v2.0-revision2`; title
   "Second revision, 1 November 2026"), and publish it.
4. Within a few minutes the release appears under Zenodo, Uploads, with its DOI. The DOI is then cited in the
   Data availability statement of the manuscript and in thesis Appendix E.

What is not deposited: the original private repository, its Git bundle and the named form exports. They are
kept unchanged and offline by the first author, under the control of the research ethics determination.

Done on 1 November 2026: release v2.0-revision2 of commit 310b029, DOI 10.5281/zenodo.23856795.

Done on 23 November 2026: release v2.1-revision3 of commit 3ee2b2e, DOI 10.5281/zenodo.24472918. Release v2.1.1 (same day, commit bfd4624, DOI 10.5281/zenodo.24481359) corrects the citation metadata and the rounding of a few supplementary values from their counts and adds the figure files of the manuscript; no existing result file changed.

Done on 3 December 2026: release v2.1.2 of commit c09ee8a, DOI 10.5281/zenodo.24789554 (documentation and metadata; an output file name and a comment in src/05_manuscript; no result changed). All versions: DOI 10.5281/zenodo.23856794.

Checked on 4 December 2026 against the Zenodo versions list (api/records/23856795/versions): for each of the four releases the archived file has the same size and MD5 as the archive that GitHub generates for the tag, and the same files as `git archive <tag>`. Zenodo lists v2.0-revision2 under the version label "revision-2", the label in `.zenodo.json` at that tag. The Zenodo record of v2.1.1 was last modified on 30 November 2026, and its description gives the manuscript title of that date rather than the one in `.zenodo.json` at tag v2.1.1; its file is unchanged.
