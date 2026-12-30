# Local archive replay interface

The [API index](index.md) maps replay, sampling and analysis commands to
their sources. These guides are maintained by hand alongside the CLI and
[section reference](../analysis/modules.md).

The [archive replay script](../replay_archive.py) is a local command for
reproducing publication evidence from checked-in aggregate artifacts. Use the
[reproduction guide](../reproduce.md) for checkout and manuscript build setup.
The separate [analysis workflow](../medicaid_analysis.md) documents the
full pipeline and its raw input requirements.

Run `python3 docs/replay_archive.py` from a repository checkout containing
the pinned commit `19ced1e2c5c41ffaf489622d4f85f988ae9aecd9` from default
branch history. The script requires Git and Python's standard library.
It derives its paths from its own location and accepts no argument options.

## Input contract

The script reads three Git blobs by path and pinned revision: the annual
summary CSV, the overall summary JSON, and the published annual spending PNG.
Each blob must match the SHA-256 in the [source manifest](../replay_archive.py).
The replay uses aggregate values from the CSV and JSON to compare annual
and overall totals. The absolute payment difference may be at most two US
dollars, and the claim counts must agree exactly. The command reads these
historical blobs without opening a raw dataset file or querying a service.

## Output contract

| Output | Contents |
| --- | --- |
| `output/data/archive-evidence.json` | Source revision and the three input paths and digests, source row count and date bounds, and the archived overall claim total. Overall payments are expressed in trillions of US dollars and annual payments in billions. Both use an increment of 0.001 in the indicated unit. |
| `output/figures/archived-yearly-spending.png` | Byte-for-byte copy of the verified source figure. |
| `output/figures/figure_registry.json` | Figure label, filename, caption, alternative text, and source path used by the manuscript build. |

The command creates the output directories if needed and replaces the listed
files on a successful replay. If a source object is missing, a digest differs,
or the totals fail to agree, the command exits with an error before staging
new artifacts. Existing files can remain after a failed run, so check the
process exit status before using them. The
[reproduction guide](../reproduce.md) covers the separate Template render and
validation steps.
