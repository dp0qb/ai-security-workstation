"""Controlled outcomes in owned review fixtures; failing results are intentional."""
import pytest

def test_ordinary_pass():
    assert 2+2==4

def test_ordinary_fail():
    assert 2+2==5

@pytest.mark.skip(reason="not selected in this fixture")
def test_ordinary_skip():
    raise AssertionError("a skipped case must not run")

@pytest.mark.xfail(reason="known review control")
def test_expected_failure():
    assert 2+2==5

@pytest.mark.xfail(reason="non-strict control",strict=False)
def test_unexpected_pass():
    assert 2+2==4

@pytest.mark.xfail(reason="strict control",strict=True)
def test_strict_unexpected_pass():
    assert 2+2==4
