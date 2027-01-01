# ksp25: the work that did not land

Every area's landed work is on the branch and described in its note; the
checkpoint patches and harnesses of those areas are in this directory's git
history (removed at the close). What is left is the text of
the batches the notes and `../SUMMARY.md` list as deferred. Each patch is
against `f04724c0a`, the brief's commit, **not the tip**: read it as a draft
beside the note, which says what each hunk is and what is unproved.

| file | what | est. | read |
|---|---|---:|---|
| `m-disk-wip.patch` | diskops.inc, the disk clone's registers; wants a harness over the clone's read, write and seek first | -280 DISKOPS.DRV | `../m-disk.md` |

Delete a file when its batch lands or is written off.
