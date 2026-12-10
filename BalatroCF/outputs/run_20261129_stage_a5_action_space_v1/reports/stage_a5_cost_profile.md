# Stage A.5 — 成本与执行记录

| Cost | Stage A.5 actual |
|---|---:|
| New game attempts | 0 |
| New seed | 0 |
| State-changing RPC calls (including load/action) | 0 |
| All live RPC calls | 0 |
| LLM/API calls | 0 |
| Live engine minutes | 0 |
| Historical checkpoints audited | 13 |
| Non-executing local rule selections | 39 |

The offline audit script measured 0.457 seconds; final regression suite measured 0.53 seconds. The full final test command was `pytest -q benchmark/tests` and returned 65 passed. An earlier integration attempt found one code defect (`NameError` from an inner assessor import); it was fixed, and the final full suite passed. A prior focused test had an incorrect test fixture key and was corrected before the final full run.

Archived run82/run83 records show approximately 3,990.7 seconds for 475 environment actions in run82, with measured action-RPC elapsed time about 3,794.7 seconds (95.1%); Stage A.5 did not repeat that expensive measurement. This elapsed time includes Balatro/mod animation and server-side waiting as well as transport; it is not network latency. Historical save/load timing was not separately measured here.

No incremental engine cost or cost per newly captured real decision can be estimated from this run. The new recorder saves a checkpoint only when the stratified sampler chooses a state, but no live save was attempted. Exact serialization, save/load, readiness, and transition waits require a restored runtime.

