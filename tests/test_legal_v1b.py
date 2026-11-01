"""FakeLLM + EVREC/proxy ladder for v1b methods. No network."""

from legal.v1b import METHODS, _evrec_check, run_method


def test_fake_proxy_and_evrec_for_every_v1b_method():
    for name in METHODS:
        fake = run_method(name, "fake")
        assert fake.llm_calls == 0
        assert fake.text
        check = _evrec_check(name, fake.text, METHODS[name]["role"])
        assert check["ok"], check
        proxy = run_method(name, "proxy")
        assert proxy.llm_calls == 0
        assert proxy.mode == "proxy"
        assert "EVREC" in proxy.note or "EVREC" in proxy.text
