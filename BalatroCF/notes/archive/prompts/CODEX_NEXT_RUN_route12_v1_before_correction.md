# Route 1 × Route 2 probe-discovery run complete: next gate is real-engine validation

Current run: `outputs/egcpd/run_20260930_route12_probe_discovery/`.

Route 1 is structural constraint generation (legal-action equality plus an
engine-grounded future affordability crossing). Route 2 is fixed-budget paired
engine execution with confidence-width adaptive allocation. The run compared
random-uniform, constrained-uniform, and constrained-adaptive arms on a finite
toy engine. Its report and raw data are immutable historical evidence; do not
overwrite prior EGCPD runs.

Results are algorithmic only: combined constrained-adaptive yielded 1.532x the
random certified-TP rate per engine action call (paired bootstrap 95% [1.259,
1.882]); this is not a universal 10x claim. C-PRED/C-INC, Balatro, API, and
model evaluation remain `not_tested`.

Next allowed step: port the structural constraint and adaptive allocation ledger
to a small real Balatro money-parent validation, preserving the Main and
supplemental frozen sets, logging rejected candidates, and preventing any use
of model outcomes in discovery.
