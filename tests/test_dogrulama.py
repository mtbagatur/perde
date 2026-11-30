from perde import dogrulama as d


def test_tckn():
    assert d.tckn_gecerli("10000000146")
    assert d.tckn_gecerli("100 000 001 46")
    assert not d.tckn_gecerli("10000000147")
    assert not d.tckn_gecerli("00000000000")
    assert not d.tckn_gecerli("1234567890")


def test_vkn():
    assert d.vkn_gecerli("1234567890")
    assert not d.vkn_gecerli("1234567891")


def test_iban():
    assert d.iban_gecerli("TR33 0006 1005 1978 6457 8413 26")
    assert not d.iban_gecerli("TR33 0006 1005 1978 6457 8413 27")
    assert not d.iban_gecerli("DE89370400440532013000")


def test_luhn():
    assert d.luhn_gecerli("4111 1111 1111 1111")
    assert not d.luhn_gecerli("4111 1111 1111 1112")
