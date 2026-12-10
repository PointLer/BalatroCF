# D7 run manifest

- run_id: `run_20260927_234723_d7b` (补齐 D7 首轮遗漏的 P001/P005/P009，并合并 D7 证据)
- source instruction snapshot: `EXECUTION_PROMPT.md`
- D7 instruction SHA-256: `FF7CCF6B6F04A0CF37C73E4EEF3EF8C9A81D54835FB40B7B1B2654D43A935BAE`
- commands: `python outputs/c_pilot_01/run_20260927_234547_d7/d7_probe.py`; `python outputs/c_pilot_01/run_20260927_234723_d7b/d7b_probe.py`; `python outputs/c_pilot_01/run_20260927_234723_d7b/aggregate_d7.py`
- parents: 12 existing candidate parents; no new seeds; no model-conditioned selection
- real engine probe: 24 branches; 12 high second purchases executed
- source routing: D4 traces for 9 parents, D2 traces for P001/P005/P009; omission was logged and corrected
- model/reference Q calls: 0
