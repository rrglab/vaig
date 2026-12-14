# VAIG

Evaluate evidence and risk before relying on AI-generated assessments. Standalone Python instruments, not an authorization or enforcement service.

## Start here

Requires Git and Python 3.10+.

```sh
git clone https://github.com/rrglab/vaig.git
cd vaig
python -m venv .venv
. .venv/bin/activate
python -m pip install -e '.[test]'
python -m pytest -q
python examples/demo.py
```

The example checks synthetic, untrusted scanner evidence and reports UNVERIFIED. No model, API key, or service is required. **AI agent?** Read [AGENTS.md](AGENTS.md).

## Instruments

- Evidence intake and exact artifact bindings (`vaig.evidence_intake`).
- Judge reliability and insufficient-evidence detection (`vaig.judge_reliability`).
- Alternative explanations and analytic tradecraft (`vaig.epistemic_underdetermination`, `vaig.analytic_tradecraft`).
- Transition risk under explicit calibration (`vaig.transition_risk`).
- Digest-bound scanner evidence (`vaig.skill_security`).
- Assessment-only vocabulary (`vaig.assessment_vocabulary`); legacy AARM is compatibility code, never an authorization API.

A favorable assessment does not grant installation approval, action authority, safety certification or proof of truth. Missing evidence is not a passing result. Synthetic tests are not field validation. This release intentionally excludes the internal orchestration stack, private research and production configuration.

## License

[RSAL 1.0](LICENSE). A REHT Research Group source-available project; legacy Apache-2.0 grants remain.

## Licensing (prospective)
[RSAL 1.0](LICENSE): up to two commercial human users free; from the third a commercial license is required for RSAL-covered material. AI agents do not count. Prior Apache-2.0 grants and third-party terms remain valid. [Paid subscriptions](https://github.com/rrglab/rrglab/blob/main/COMMERCIAL-SUBSCRIPTION-POLICY.txt).
