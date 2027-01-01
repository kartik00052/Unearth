from tests.evals.adversarial_corpus import run_corpus


def test_adversarial_corpus_has_zero_false_allows() -> None:
    result = run_corpus()
    assert result.false_allows == 0
    assert result.passed == result.total
    assert result.total >= 20
