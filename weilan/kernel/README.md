# kernel

Dynamics authority layer.

## Responsibility

Kernel owns the bottom-level loop:

```text
Carrier -> Competition -> Holder/Oligarch -> Pressure -> Collapse -> Trace -> Regroup -> Next Competition
```

No higher layer may bypass this loop when claiming dynamics control.

## Key Files

- `carrier.py`: carrier schema.
- `guards.py`: `VoidGuard`, `ConservationGuard`.
- `operators.py`: `CompetitionOperator`, `OligarchDetector`, `CollapseGate`, `RegroupContractReader`.
- `cycle.py`: read-only competition/cycle contract.
- `step.py`: committed kernel state step.
- `collapse_regroup_path.py`: hardened collapse/regroup path.
- `kernel_smoke.py`: kernel smoke check.
- `KERNEL-PRINCIPLE-CONTRACT.md`: long-form principle contract.

## Current Hard Gates

- Active carriers must pass `VoidGuard` before competition field construction.
- q must be conserved after collapse/regroup.
- collapse/regroup must not produce void-boundary-invalid carriers.
- regroup distribution must reduce max q, not decrease effective count, and not decrease entropy.

## Verify

```bash
python -m weilan.agent_gate
python -m weilan.kernel.kernel_smoke
```

## Upstream

Raw or projected carriers from semantic, memory, runtime, or future percept-frame layers.

## Downstream

WIR projection, runtime read view, memory trace, and future output/feedback slices.

## Known Risks

Historical receipts may still describe earlier softer gate behavior. Trust current gate output over old ready fields.
