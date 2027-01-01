"""recon-gap: the start of the evidence period on the real ledger, before and after the change. Dates only.

    python real_blocks.py <folder of the base commit> <folder of the changed commit> <ledger file> <activation date>

Reads the ledger file and prints no amount, quantity or key. Writes nothing.
"""
import importlib.util
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
if len(sys.argv) != 5:
    sys.exit(__doc__)
OLD, NEW = (Path(item).resolve() / "manage-us-stock-strategy/scripts" for item in sys.argv[1:3])
sys.path.insert(0, str(NEW))


def load(folder, name):
    spec = importlib.util.spec_from_file_location(name, folder / "auto_core_reconcile.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


old, new = load(OLD, "old_reconcile"), load(NEW, "new_reconcile")
entries = [json.loads(line) for line in Path(sys.argv[3]).read_bytes().splitlines() if line.strip()]
blocks, different = [], 0
for entry in entries:
    if entry.get("cash_flow_declaration") is not None:  # as read_ledger_blocks
        blocks.append(entry["cash_flow_declaration"])
    before, after = (module.evidence_period_start(blocks, sys.argv[4]) for module in (old, new))
    if before != after:
        different += 1
        print(f"after revision {entry.get('state_revision_after')}: {before} -> {after}")
print(f"revisions {len(entries)}, different starts {different}, now {before} -> {after}")
