# Source Compatibility Port

The MIT-licensed author QSRLib fork belongs to the supplied Duckworth method;
it is not a fourth baseline paper. The pinned commit and per-file original,
syntax-conversion and final compatibility hashes are in `provenance.json`.
Python 2 syntax was mechanically converted with Python 3.12 `lib2to3`.

Manual fixes remove the obsolete exceptions import and replace `numpy.NaN` by
`numpy.nan`. Graph label encoding makes dictionaries/strings sortable in Python 3,
canonicalizes dictionary key order, and uses signed 64-bit SHA256-derived IDs to
avoid randomized string hashes. Existing shortest-path labels, edge sorting,
episode selection and graphlet enumeration remain in use. Warning suppression is
scoped without changing caller policy. Original reference checkouts are untouched.

These are compatibility changes, not a research contribution. IDs cannot equal
Python 2 hashes. Tests establish vertex permutation, dictionary order and hash-seed
consistency, but not whole-source vocabulary equality. Original QDC/QTC/TPCC
CSV/expected-relation fixtures are independently compared without ROS. Known
legacy identity comparisons remain in the source algorithm.

The thesis experiment repository has no confirmed redistribution license and is
not bundled. Observation parsing and orchestration are independently implemented.
