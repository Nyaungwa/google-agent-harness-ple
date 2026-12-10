from ple_harness.tools import calc


def test_unit_conversion():
    assert calc.evaluate("12 ft to m").startswith("3.6576")
