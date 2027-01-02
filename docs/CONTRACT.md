# Crash-consistency contract

- I1 durability: an acknowledged sync write or delete must survive.
- I2 no holes: recovery may expose only a prefix state, not a torn combination of operations.
- I3 no phantoms: recovered values must correspond to an issued write.
- I4 recovery succeeds: every complete image must open and check all live files.
- I5 idempotent recovery: re-opening an already recovered disk must not change its state.
- I6 usable after recovery: follow-up operations must behave like any other workload.