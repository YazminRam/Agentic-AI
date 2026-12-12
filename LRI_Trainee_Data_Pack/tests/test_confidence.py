def combine_confidence(
    classification_confidence,
    assessment_confidence
):
    return round(
        min(
            classification_confidence,
            assessment_confidence
        ),
        2
    )


def test_combined_confidence():

    assert combine_confidence(
        0.99,
        0.78
    ) == 0.78


def test_combined_confidence_preserves_lower_classification():

    assert combine_confidence(
        0.65,
        0.90
    ) == 0.65