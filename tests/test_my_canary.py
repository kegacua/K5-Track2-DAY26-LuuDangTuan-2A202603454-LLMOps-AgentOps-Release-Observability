from lab.canary import StickyRouter


def test_rollout_keeps_an_existing_session_stable():
    router = StickyRouter()
    session = next(str(i) for i in range(1000) if 5 <= router.bucket(str(i)) < 25)
    router.set_percent(5)
    assert router.assign(session) == "stable"
    for percent in (25, 50):
        router.set_percent(percent)
        assert router.assign(session) == "stable"
    router.end_session(session)
    assert router.assign(session) == "canary"


def test_abort_drains_only_active_canaries():
    router = StickyRouter()
    router.set_percent(100)
    for session in ("z", "a", "closed"):
        assert router.assign(session) == "canary"
    router.end_session("closed")
    assert router.abort() == ["a", "z"]
    assert router.canary_percent == 0
    assert router.assign("z") == "canary"
    assert router.assign("new") == "stable"
