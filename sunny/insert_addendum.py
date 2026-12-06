"""Insert Sunny's Milestone 3 cells into Amy's group notebook at the right places.

Usage (from the repo root, on branch milestone-3-sunny):
    python sunny/insert_addendum.py

Reads  milestone_3/Team_100_Milestone_3.ipynb  and  sunny/ms3_addendum_for_group_notebook.ipynb,
writes milestone_3/Team_100_Milestone_3.ipynb in place (a backup is kept as .bak.ipynb).
The addendum has three blocks, separated by their first headings:
  A: '### 2.5b' + '### 2.5c'  -> before Amy's '### 2.6'
  B: '### 4.1b'               -> between Amy's '### 4.1' and '### 4.2' (that markdown cell is split)
  C: '### 4.4b'               -> before Amy's '### 4.5'
"""
import shutil
from pathlib import Path
import nbformat as nbf

AMY = Path("milestone_3/Team_100_Milestone_3.ipynb")
ADD = Path("sunny/ms3_addendum_for_group_notebook.ipynb")

amy = nbf.read(AMY, as_version=4)
add = nbf.read(ADD, as_version=4)
shutil.copy(AMY, AMY.with_suffix(".bak.ipynb"))

def src(c): return "".join(c.source) if isinstance(c.source, list) else c.source
def starts(cells, head): return [i for i, c in enumerate(cells) if c.cell_type == "markdown" and src(c).lstrip().startswith(head)]
if any(starts(amy.cells, h) for h in ("### 2.5b", "### 4.1b", "### 4.4b")):
    raise SystemExit("addendum already inserted; nothing done")

# split the addendum into its three blocks
iA, iB, iC = (starts(add.cells, h)[0] for h in ("### 2.5b", "### 4.1b", "### 4.4b"))
blockA, blockB, blockC = add.cells[iA:iB], add.cells[iB:iC], add.cells[iC:]

cells = list(amy.cells)

# C first (so earlier indices stay valid), then B, then A
i = starts(cells, "### 4.5")[0]
cells[i:i] = blockC

i = next(k for k, c in enumerate(cells) if c.cell_type == "markdown" and "### 4.2" in src(c))
text = src(cells[i])
if text.lstrip().startswith("### 4.2"):
    cells[i:i] = blockB
else:  # 4.1 and 4.2 share one markdown cell: split it
    head, tail = text.split("### 4.2", 1)
    cells[i] = nbf.v4.new_markdown_cell(head.rstrip())
    cells[i + 1:i + 1] = blockB + [nbf.v4.new_markdown_cell("### 4.2" + tail)]

i = starts(cells, "### 2.6")[0]
cells[i:i] = blockA

amy.cells = cells
nbf.write(amy, AMY)
print(f"inserted {len(blockA)} + {len(blockB)} + {len(blockC)} cells -> {AMY} ({len(cells)} cells); backup at {AMY.with_suffix('.bak.ipynb')}")
