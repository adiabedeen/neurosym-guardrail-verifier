# neurosym-guardrail-verifier

Counterexample-guided neuro-symbolic verification for structured LLM outputs. Rather than relying on unconstrained self-consistency or prompt-only guardrails, candidate model outputs are checked against formal domain invariants and repaired using minimal counterexample feedback.

## Components
- `src/neurosym/rule_compiler.py`: Evaluates propositional antecedents, consequents, and linear numeric bounds, emitting minimal counterexample diagnostics on violation.
- `src/neurosym/cegar_loop.py`: Iterative Counterexample-Guided Abstraction Refinement (CEGAR) controller bounding repair steps.
- `benchmarks/regulatory_stress_suite.py`: Dangerous-goods classification stress harness demonstrating multi-invariant convergence.

## Usage
```bash
pip install -e ".[dev]"
pytest -v
python benchmarks/regulatory_stress_suite.py
```
