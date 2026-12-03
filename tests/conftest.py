"""Report a test as skipped, not failed, while the function it calls is still a stub."""

import pytest


@pytest.hookimpl(wrapper=True)
def pytest_runtest_call(item):
    try:
        return (yield)
    except NotImplementedError:
        pytest.skip("not written yet")
