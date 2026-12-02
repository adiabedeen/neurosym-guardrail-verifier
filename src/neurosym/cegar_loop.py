from __future__ import annotations
from dataclasses import dataclass
from typing import Any, Callable
from .rule_compiler import RuleSetVerifier, VerificationOutcome


@dataclass(frozen=True)
class RefinementTrace:
    converged: bool
    iterations: int
    final_state: dict[str, Any]
    history: list[VerificationOutcome]


class CEGARRefinementEngine:
    """Counterexample-Guided Abstraction Refinement (CEGAR) loop for LLM structured generation."""

    def __init__(self, verifier: RuleSetVerifier, max_iterations: int = 4) -> None:
        self.verifier = verifier
        self.max_iterations = max_iterations

    def run(
        self,
        prompt: str,
        generator_fn: Callable[[str, list[str]], dict[str, Any]],
    ) -> RefinementTrace:
        constraints: list[str] = []
        history: list[VerificationOutcome] = []
        state: dict[str, Any] = {}

        for step in range(1, self.max_iterations + 1):
            state = generator_fn(prompt, constraints)
            outcome = self.verifier.verify(state)
            history.append(outcome)

            if outcome.is_sat:
                return RefinementTrace(
                    converged=True,
                    iterations=step,
                    final_state=state,
                    history=history,
                )

            # Accumulate minimal counterexample constraints for next decoding pass
            for item in outcome.unsat_core_feedback:
                if item not in constraints:
                    constraints.append(item)

        return RefinementTrace(
            converged=False,
            iterations=self.max_iterations,
            final_state=state,
            history=history,
        )
