# ksp25: the work that did not land

Every area's landed work is on the branch and described in its note; the
checkpoint patches and harnesses of those areas are in this directory's git
history (removed at the close). What is left is the text of
four batches the notes and `../SUMMARY.md` list as deferred. Each patch is
against `f04724c0a`, the brief's commit, **not the tip**: read it as a draft
beside the note, which says what each hunk is and what is unproved.

| file | what | est. | read |
|---|---|---:|---|
| `gfx-softgfx-wip.patch` | softgfx.inc S1-S7 | -73 kern_big | `../gfx.md` |
| `assoc-filecp-wip.patch` | filecp.inc, batch B; did not assemble on kern_mega | -50 a kernel | `../assoc.md` |
| `mega-b-wip.patch`, `mega-b-r286.old` | the reflection, batch 2 (R1-R16), half applied; R10 needs a real 286 path (86Box `vm/286`) | -130 kern_mega | `../mega-b.md` |
| `m-disk-wip.patch` | diskops.inc, the disk clone's registers; wants a harness over the clone's read, write and seek first | -280 DISKOPS.DRV | `../m-disk.md` |

Delete a file when its batch lands or is written off.
