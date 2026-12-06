from app.privacy import mask_pii


def test_intentional_failure():
    # DEMONSTRATION ONLY: deliberately wrong expectation; never merge into main.
    assert mask_pii('demo@example.com').text == 'demo@example.com'
