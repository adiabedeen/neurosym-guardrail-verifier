from neurosym import CEGARRefinementEngine, ComplianceRule, RuleSetVerifier


def test_unsat_core_feedback_drives_convergence() -> None:
    rules = [
        ComplianceRule(
            rule_id="R1",
            description="Must be regulated",
            antecedent={"category": "HAZMAT"},
            consequent={"regulated": True},
        )
    ]
    verifier = RuleSetVerifier(rules)
    engine = CEGARRefinementEngine(verifier, max_iterations=3)

    def solver(_prompt: str, feedback: list[str]) -> dict[str, object]:
        return {"category": "HAZMAT", "regulated": len(feedback) > 0}

    trace = engine.run("test", solver)
    assert trace.converged is True
    assert trace.iterations == 2
