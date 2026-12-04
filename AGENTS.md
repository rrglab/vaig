# Agent entry point — vaig

`vaig/evidence_intake.py` binds evidence; `vaig/analytic_tradecraft.py` assesses it. Start with `examples/demo.py` and the relevant `tests/` cases. Read [README.md](README.md) for project scope.

## Verify locally

Use Python 3.10+ from a clean checkout. Run only the fixture commands below; report the exact revision, results and any skips.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -e '.[test]'
python -m pytest -q
python examples/demo.py
```

## Boundaries

The bundled example intentionally reports `UNVERIFIED` for untrusted scanner evidence. Do not weaken this outcome to get a passing demo. An assessment does not grant installation or execution authority.
