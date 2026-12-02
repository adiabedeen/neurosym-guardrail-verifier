from __future__ import annotations
from typing import Any
from neurosym.cegar_loop import CEGARRefinementEngine
from neurosym.rule_compiler import ComplianceRule, RuleSetVerifier


def mock_llm_solver(prompt: str, feedback: list[str]) -> dict[str, Any]:
    # Initial draft hallucinates non-restricted status and excessive PAX weight
    state: dict[str, Any] = {
        "un_number": "UN3480",
        "transport_mode": "PAX_AIR",
        "chemistry": "LITHIUM_METAL",
        "packing_instruction": "PI968",
        "is_regulated": False,
        "net_weight_kg": 4.0,
    }
    for msg in feedback:
        if "packing_instruction=PI965" in msg:
            state["packing_instruction"] = "PI965"
        if "is_regulated=True" in msg:
            state["is_regulated"] = True
        if "net_weight_kg <= 2.5" in msg:
            state["net_weight_kg"] = 2.0
    return state


def main() -> None:
    rules = [
        ComplianceRule(
            rule_id="R1_UN3480_PI",
            description="UN3480 requires PI965 and regulated flag.",
            antecedent={"un_number": "UN3480"},
            consequent={"packing_instruction": "PI965", "is_regulated": True},
        ),
        ComplianceRule(
            rule_id="R2_PAX_WEIGHT",
            description="PAX air lithium metal max 2.5 kg.",
            antecedent={"transport_mode": "PAX_AIR", "chemistry": "LITHIUM_METAL"},
            numeric_bound={"field": "net_weight_kg", "op": "<=", "value": 2.5},
        ),
    ]
    engine = CEGARRefinementEngine(RuleSetVerifier(rules), max_iterations=4)
    trace = engine.run("Classify UN3480 shipment", mock_llm_solver)
    print(f"Converged: {trace.converged} in {trace.iterations} iterations")
    print(f"Verified State: {trace.final_state}")


if __name__ == "__main__":
    main()
