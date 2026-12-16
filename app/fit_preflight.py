"""Read-only local preflight. Use only in an authorized private workspace."""
import argparse
import json
import re
from pathlib import Path

from app.fit_guard import verify_fit_inputs
from app.fit_store import FitNotFound, get_fit


def preflight(root, workspace_id, fit_id):
    if not re.fullmatch(r"[a-zA-Z0-9_-]+", workspace_id):
        raise ValueError("invalid scope")
    case, revision = get_fit(root, workspace_id, fit_id)
    if case.get("workspace_id") != workspace_id:
        raise FitNotFound("not found")
    snapshot = verify_fit_inputs(root, case)
    return {"version": revision, "product_snapshot_id": snapshot["snapshot_id"], "inputs_current": True}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    cli.add_argument("workspace")
    cli.add_argument("assessment")
    args = cli.parse_args()
    try:
        print(json.dumps(preflight(args.root, args.workspace, args.assessment)))
    except (ValueError, FitNotFound) as exc:
        cli.exit(1, str(exc) + "\n")
