from __future__ import annotations
from dataclasses import dataclass
from typing import Any
import operator

_OPS = {
    "<=": operator.le,
    "<": operator.lt,
    ">=": operator.ge,
    ">": operator.gt,
    "==": operator.eq,
}


@dataclass(frozen=True)
class ComplianceRule:
    rule_id: str
    description: str
    antecedent: dict[str, Any]
    consequent: dict[str, Any] | None = None
    numeric_bound: dict[str, Any] | None = None


@dataclass(frozen=True)
class VerificationOutcome:
    is_sat: bool
    violated_rules: list[ComplianceRule]
    unsat_core_feedback: list[str]


class RuleSetVerifier:
    """Evaluates structured LLM reasoning states against declarative first-order invariants."""

    def __init__(self, rules: list[ComplianceRule]) -> None:
        self.rules = rules

    def _matches_antecedent(self, state: dict[str, Any], antecedent: dict[str, Any]) -> bool:
        return all(state.get(k) == v for k, v in antecedent.items())

    def verify(self, state: dict[str, Any]) -> VerificationOutcome:
        violated: list[ComplianceRule] = []
        feedback: list[str] = []

        for rule in self.rules:
            if not self._matches_antecedent(state, rule.antecedent):
                continue

            rule_failed = False
            if rule.consequent:
                for k, expected_v in rule.consequent.items():
                    if state.get(k) != expected_v:
                        rule_failed = True
                        feedback.append(
                            f"[{rule.rule_id}] Counterexample: expected `{k}={expected_v}`, got `{state.get(k)}`."
                        )

            if rule.numeric_bound:
                field = rule.numeric_bound["field"]
                op_str = rule.numeric_bound["op"]
                limit = float(rule.numeric_bound["value"])
                actual = state.get(field)
                if actual is None or not _OPS[op_str](float(actual), limit):
                    rule_failed = True
                    feedback.append(
                        f"[{rule.rule_id}] Bound violation: `{field}={actual}` fails `{field} {op_str} {limit}`."
                    )

            if rule_failed:
                violated.append(rule)

        return VerificationOutcome(
            is_sat=(len(violated) == 0),
            violated_rules=violated,
            unsat_core_feedback=feedback,
        )
