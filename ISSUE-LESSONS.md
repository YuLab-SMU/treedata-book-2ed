# Closed-issue lessons and where they landed

Generated 2026-12-17 from all closed issues of `YuLab-SMU/tidytree` (19),
`treeio` (58), `ggtree` (425) and `ggtreeExtra` (22) — 524 issues in total.
Full per-repo evidence (issue numbers, verbatim thread quotes and paste-ready
English text) is in `../issue-lessons/{tidytree,treeio,ggtree-2024plus,ggtree-legacy,ggtreeExtra}.md`.

Principle applied: an issue becomes a book note only when it reveals a
reusable API contract, a benign message worth explaining, a version boundary,
or a workaround for a documented design limit. One-off "update your packages"
threads without a diagnosable cause were not added.

## Consolidated themes

| Theme | Issues (representative) | Where it landed |
|---|---|---|
| Version skew / dependency drift | tidytree#40, treeio#125/#127/#32/#45/#109, ggtree#601/#625/#663/#664/#667/#682/#698/#704, legacy#91/#395/#399/#400/#544/#588, ggtreeExtra#1/#10/#13/#20/#29 | `A-app-faq.qmd` → new `### Version compatibility {#sec-faq-version}` (plus the ggiraph workflow in `12_interactive_ggtree.qmd`) |
| Benign startup/render messages | tidytree#10/#47/#48, treeio#37/#45/#109, legacy#577/#335 | `A-app-faq.qmd` → `### Multiple "phylo" class in cache`, `### Startup messages about S3 methods`; `10_ggtree_tree_with_data.qmd` callout |
| Tree-object conversion contracts | tidytree#5/#7/#35/#50, treeio#36/#49/#59/#87/#120/#134 | `03_tidytree.qmd` (class preservation, `as.treedata()`, reroot, `MRCA()`, `groupOTU()`) |
| Reader / file-format choice | treeio#47/#66/#71/#98/#114/#121/#132/#13/#111/#22/#31/#432 | `02_treeio_importing_tree.qmd`, `04_treeio_exporting_tree.qmd` |
| Data-to-tree mapping | ggtreeExtra#8/#25, legacy#191/#331/#120, ggtree#667/#669/#686/#700 | `10_ggtree_tree_with_data.qmd` (`%<+%` joins, `gheatmap()` row names, `geom_facet()` contract) |
| Coordinate / layout limits | ggtree#598/#635/#687/#689/#638/#660, legacy#31/#292/#587/#568/#359, ggtreeExtra#18 | `05_ggtree_layouts.qmd`, `09_ggtree_manipulation.qmd`, `11_ggtree_with_silhouette.qmd`, FAQ timescale/branch sections |
| Annotation semantics | ggtree#615/#691/#705/#699/#709, legacy#127, tidytree#15, ggtreeExtra#3/#7/#11/#12/#21/#25/#36 | `08_ggtree_annotation.qmd`, `13_ggtree_exts.qmd`, `15_ggtree_utilities.qmd`, FAQ aesthetic-mapping section |

## Per-repo disposition

### tidytree (19 issues)

| Lesson | Evidence | Book location | Status |
|---|---|---|---|
| "phylo class in cache" is benign; how to silence it | #10/#47/#48 | FAQ, new `### Multiple "phylo" class in cache` | landed |
| `offspring.tbl_tree_item` missing = stale tidytree | #40 | FAQ `### Version compatibility` | landed (merged) |
| Tidy verbs can strip `tbl_tree`; check `class()` before converting | #5/#7/#35 | `03_tidytree.qmd` `### Access related nodes` | landed |
| Hand-assigned `tbl_tree` triggers validation since 0.4.5 | #50 | `03_tidytree.qmd` `### The treedata object` | landed (merged) |
| `'0'` is the reserved ungrouped marker in `groupOTU()` | #15 | `03_tidytree.qmd` `#### groupOTU` | landed |
| `MRCA()` takes nodes positionally or as `.node1`/`.node2`, not `tip=` | #23 | `03_tidytree.qmd` `### Access related nodes` | landed |

Already covered: #49 (gheatmap colours), #22 (`drop.tip`), #9 (AA sequences), #11 (`self_include`), #5 subsetting half. Not book-worthy: #2/#4/#13/#14/#24.

### treeio (58 issues)

| Lesson | Evidence | Book location | Status |
|---|---|---|---|
| IQ-TREE `.treefile` vs `.iqtree`; support columns; RAxML bootstrap trees | #98/#114/#121/#20 | `02_treeio_importing_tree.qmd`, new `#### Parsing IQ-TREE output` | landed |
| Quoted/spaced NEXUS tip labels | #47/#66/#71 | `02_treeio_importing_tree.qmd` `### NEXUS tree format` | landed |
| Non-consecutive MEGA `TRANSLATE`; `read.mcmctree()`; `UTREE` | #132/#13/#111 | `02_treeio_importing_tree.qmd` MEGA/PAML subsections | landed |
| Reroot preserves labels and branch lengths since 1.37.1 | #120/#134/#18 | `03_tidytree.qmd` `## Rerooting tree` | landed |
| `drop.tip()` roots/clades vs `tree_subset()` | #119/#108/#38 | `03_tidytree.qmd` `### Removing tips` | landed |
| Helpers moved to tidytree; `Suggests` dependencies | #125/#127/#32 | FAQ `### Functions that moved between packages` | landed |
| A tidy data frame needs `tbl_tree` class and `label` column | #36/#59/#87 | `03_tidytree.qmd` `### The treedata object` | landed |
| jplace `edge_num` is not a node number | #22/#31 | `02_treeio_importing_tree.qmd` `#### Parsing EPA and pplacer output` | landed |
| `write.beast()` round-trip fidelity / multi-tree / `write.jplace()` | #131/#39/#111/#112 | `04_treeio_exporting_tree.qmd` | landed |
| S3 overwrite messages are benign/fixed | #45/#109/#37 | FAQ `### Startup messages about S3 methods` | landed |

Already covered: #17/#32/#34 (`system.file()`), #49, #38, #7, #20 (`geom_nodelab`), #24, #89, #127 (`as.treedata(pml)`). Not book-worthy: #3/#6/#21/#33/#35/#55/#57/#77/#90/#94/#129/#135.

### ggtree, closed before 2024 (360 issues, 82 deep-read)

| Lesson | Evidence | Book location | Status |
|---|---|---|---|
| Reinstall from source after a dependency upgrade | #91/#395/#399/#400 | FAQ `### Version compatibility` | landed (merged) |
| `warning_wrap` / `offspring.tbl_tree_item` = old stack | #544/#588/#287/#40 | FAQ `### Version compatibility` | landed (merged) |
| `gheatmap()` links by row names, not column order | #191 | `10_ggtree_tree_with_data.qmd` `{#sec-gheatmap}` | landed |
| gheatmap+ggnewscale warnings are cosmetic; ggnewscale ≥0.4.3 | #577/#335/#78 | `10_ggtree_tree_with_data.qmd` callout | landed |
| `geom_facet()` data contract; ggstance horizontal geoms | #331/#120 | `10_ggtree_tree_with_data.qmd` `{#sec-facet_plot}` | landed |
| `geom_inset()` Cartesian-only; circular image `angle = 0` | #31/#292/#587 | `11_ggtree_with_silhouette.qmd` | landed, then corrected: 4.5.2 added circular/fan/radial insets via `ggpp::geom_plot()` (#599); only the `angle = 0` note for image labels remains |
| `MRCA()` on the tree, vector via `.node1` | #271/#488 | `09_ggtree_manipulation.qmd` | landed |
| `groupOTU()` ungrouped entry in the legend | #127 | FAQ branch-colour section | landed |
| Numeric (non-date) timescale by shifting `p$data$x` | #164 | FAQ timescale section | landed |
| Daylight is iterative; `MAX_COUNT` trades quality for speed | #568 | `05_ggtree_layouts.qmd` unrooted paragraph | landed |
| `geom_treescale()` `label`, `offset.label`, `unit` | #359 | `05_ggtree_layouts.qmd` parameter list | landed partly: `label`/`offset.label` exist; the proposed `unit = "npc"` was never implemented in the released signature and was removed on 2026-12-17 |
| Newick "parentheses not equal" can be `;` in a label | #432 | `02_treeio_importing_tree.qmd` Newick section | landed |

Borderline, not landed: #596 (`roundrect` corner radius via `shape`) — narrow cosmetic parameter.

### ggtree, closed 2024+ (65 issues)

| Lesson | Evidence | Book location | Status |
|---|---|---|---|
| ggplot2 4.0 removed `is.waive()`; upgrade, don't patch | #663/#664/#675/#681/#707 | FAQ `### Version compatibility` | landed (merged) |
| `aes_()`/`fortify()`/`size` deprecation warnings are gone | #655/#656/#666/#673/#684/#701 | FAQ `### Version compatibility` | landed (merged) |
| §7.3.1 `gheatmap()` needs current ggtree under ggplot2 4.0 | #667/#669/#670/#686/#700 | `10_ggtree_tree_with_data.qmd` `{#sec-gheatmap-ggnewscale}` | landed |
| Plain `xlim()` censors annotation panels | #658/#637 | `15_ggtree_utilities.qmd` `{#sec-xlim_expand}` | landed |
| `geom_taxalink()` needs real tip labels / node numbers | #615/#691 | `08_ggtree_annotation.qmd` Taxa connection | landed |
| `equal_angle` annotations use the fortified `angle` column | #687 | `05_ggtree_layouts.qmd` | landed |
| Rotate a circular tree with `rotate_tree()`, not `coord_polar()` | #638/#660 | `09_ggtree_manipulation.qmd` | landed |
| Plotly is not a supported renderer from ggtree 4.0 | #682/#712 | — | not landed: the plotly appendix was removed at the author's request (2026-12-17); `12_interactive_ggtree.qmd` documents the ggiraph workflow instead |
| Install the whole stack from one release cycle | #601/#625/#645/#698/#704/#690/#706 | FAQ `### Version compatibility` | landed (merged) |
| `aes(subset=)` on character/factor columns works again | #705/#699 | FAQ `### Subsetting on character or factor values` | landed |
| `parse = TRUE` works in `geom_cladelab()` | #709 | `08_ggtree_annotation.qmd` | landed |
| Dendrogram + `theme_tree2()`/`geom_inset()`; axis direction | #598/#635/#689 | `05_ggtree_layouts.qmd` | landed |

26 low-signal issues (no maintainer diagnosis, one-off data questions, or
unresolved feature requests) were not added; see the per-repo report.

### ggtreeExtra (22 issues)

| Lesson | Evidence | Book location | Status |
|---|---|---|---|
| `width` vs `pwidth` for `geom_tile()` in `geom_fruit()` | #11/#12/#25 | `13_ggtree_exts.qmd` `{#sec-geom-fruit1}` | landed |
| `geom_fruit()` axis has no `xlim()`; values are normalised | #3/#2/#25 | `13_ggtree_exts.qmd` `{#sec-geom-fruit1}` | landed |
| Use `geom_col()` for abundance bars; legend via `fill` | #21 | `13_ggtree_exts.qmd` `{#sec-geom-fruit2}` | landed |
| `axis.params$title` / `title.height` | #7/#14 | `13_ggtree_exts.qmd` `{#sec-geom-fruit1}` | landed |
| Tree-aware join, exact keys and `NA` cleanup | #8/#25 | `10_ggtree_tree_with_data.qmd` `{#sec-attach-operator}` | landed |
| `ggbreak` incompatible with circular layout | #18 | FAQ `### Shrink outlier long branch` | landed |
| Version floors; keep the stack in sync | #1/#10/#20/#29/#13 | FAQ `### Version compatibility` | landed (merged) |
| Do not reuse `geom_fruit()` layers after `geom_fruit_list()` | #36 | `13_ggtree_exts.qmd` `{#sec-geom-fruit2}` | landed (reported behaviour, flagged as such) |

Not book-worthy: #22/#28/#4/#16/#5.

## tidytree open-issue triage (2026-12-17)

Seven of the eight open tidytree issues were replied to and closed as
`completed`: #27 (`setClassUnion` now imported since 0.4.6), #28/#33 (basic
accessors are documented in the book), #32 (named `by` vectors now work in
`full_join()`), #34 (`groupOTU.phylo()` now exported; the reserved group `0`
is documented), #42 (stale binary/version skew, already covered by the FAQ),
and #46 (extract a `treedata` tree from an `MPSE` object with
`mp_extract_taxatree()`).

#51 (`groupClade()` on single-branch clades) was **kept open**: the minimal
reprex still leaves the supplied node ungrouped on tidytree 0.4.9 / local devel
0.5.0, so it is a live bug, not a closable question.

New book text from this pass: basic tree accessors and the `isTip` distinction
(`03_tidytree.qmd` §Access related nodes), tree-aware `full_join()` keys
(`03_tidytree.qmd` §Linking external data), and `mp_extract_taxatree()`
(`14_ggtree_exts-others.qmd` §MicrobiotaProcess).

## treeio open-issue triage (2026-12-17)

`treeio` had a single open issue, #91 (`as.treedata sequence length`). Its
thread already contained the diagnosis — sequences are matched to tree nodes
by name, so a missing name gives an empty sequence — and treeio 1.37.1
replaced the unhelpful `seqA should have equal length to seqB` error with a
message that names the node and the two lengths. No `fit.rds` was ever
supplied, so a reply explaining the mechanism and inviting a reopening with a
reprex was posted and the issue was closed as `not_planned`. The repo now has
zero open issues. The lesson (unique node labels, convert before reordering,
and the improved diagnostic) was added to `02_treeio_importing_tree.qmd` in
the `as.treedata(pml)` example.

## Open-issue triage (2026-12-17, ggtree)

All 136 open `ggtree` issues were triaged against local devel (4.5.2.003),
sibling packages and the book. Full per-issue verdicts, paste-ready replies and
evidence are in `../issue-lessons/triage-{early,mid1,mid2,recent}.md`.

- **109 issues were replied to and closed**: 79 `completed` (fixed, answered,
  or the feature now exists) and 30 `not_planned` (design limit, obsolete,
  duplicate, wrong repo, or stale no-repro with a current-version check).
  Zero failures; verified that exactly the intended issues remain open.
- **27 issues deliberately remain open**: #103, #163, #221, #386, #389,
  #428, #451, #465, #504, #509, #532, #553, #557, #558, #562, #573, #600,
  #603, #604, #605, #610, #633, #640, #643, #644, #649, #685 — live bugs,
  unresolved feature requests, or issues needing reporter data.
- New book lessons landed from this triage: tip-label colour mapping and
  legends (#602/#608, ch6), `ggdensitree()` versus `ggtree(multiPhylo)` and
  `align.tips` (#221/#134/#437, ch6), values inside heatmap cells
  (#154/#208, ch10), `gheatmap()` border/`color = NA`/`geom_raster` caveats
  (#435/#450/#572/#262, ch10), `msaplot()` exact-name matching (#172, ch10),
  `read.treetime()` (#583, ch2), `axis.params$limits` (#565, ch13),
  legends need `aes()` (#560, FAQ), non-portable node numbering (#333, FAQ),
  short branches and NJ negative lengths (#345/#305, FAQ), fan/circular
  treescale placement and `theme_tree2()` bar thickness (#234/#613, ch5),
  `hclust` → `as.phylo()` equal edge lengths (#556, ch5), collapsing by family
  and circular triangle curvature (#280/#593, ch9), and layout-on-plot plus
  `nudge_x`/`nudge_y` (#352, ch5).
- Two earlier notes were corrected during this pass: `geom_inset()` gained
  circular/fan/radial support in 4.5.2 (#599), and the proposed
  `geom_treescale(unit = "npc")` was never implemented and was removed.

## Verification (2026-12-17)

- `git diff --check` passes.
- On 2026-12-17 the author asked to drop the plotly material: `ggtree-plotly.qmd`
  and its child include in `A-app-tools.qmd` were removed, and the plotly
  mentions in `12_interactive_ggtree.qmd` and `15_ggtree_utilities.qmd` were
  replaced by pointers to the ggiraph workflow in Chapter 12. No plotly
  references remain in the `.qmd` sources.
- Code fences are balanced in every edited `.qmd`; callout blocks (`:::`) are
  balanced in every edited file; all new cross-reference anchors resolve.
- `python3 tools/check-refs.py` passes. Adding `#### Parsing IQ-TREE output`
  shifted two hardcoded section numbers, which were corrected in
  `02_treeio_importing_tree.qmd` (2.3.2.2 → 2.3.2.3) and
  `04_treeio_exporting_tree.qmd` (2.3.2.11 → 2.3.2.12).
- A full `make html` could not complete in this environment: chapters 1–6
  rendered, then `07_ggtree_tree_objects.qmd` (`fig-fp4d`) failed on the local
  `phylobase`/`treelayout` combination (`cannot coerce class 'phylo4' to a
  data.frame`), and an earlier attempt hit a `conflicted::data` ambiguity in
  the same untouched chapter. These are pre-existing environment/package
  issues, not caused by the edits. Re-run `make html` in the normal build
  environment before publishing.
