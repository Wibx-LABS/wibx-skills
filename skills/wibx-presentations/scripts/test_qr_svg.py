#!/usr/bin/env python3
"""Testa os endereços que o qr_svg.py aceita: python3 test_qr_svg.py"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from qr_svg import check_url  # noqa: E402


class Address(unittest.TestCase):
    def test_public_names(self):
        for url in ("https://mockup.exemplo.com.br/m/abc", "https://exemplo.com/?a=1#b", "https://exemplo.com./x", "https://EXEMPLO.com", "https://exemplo.com:443/x", "https://xn--exmplo-dva.com"):
            check_url(url)

    def test_refused(self):
        for url in ("", "exemplo.com", "http://exemplo.com", "https://", "https://a:b@exemplo.com", "https://@exemplo.com", "https://exemplo.com/a b", "https://exemplo.com:8443",
                    "https://x.trycloudflare.com", "https://x.trycloudflare.com./m", "https://X.TryCloudflare.com", "https://x.ngrok-free.app", "https://x.loca.lt", "https://abc-3000.brs.devtunnels.ms",
                    "https://10-0-0-1.nip.io", "https://10.0.0.1", "https://8.8.8.8", "https://[::1]/", "https://[fd00::1]", "https://127.1", "https://0x7f.1", "https://2130706433",
                    "https://localhost", "https://localhost.", "https://caixa", "https://caixa.local", "https://caixa.local.", "https://caixa.x.ts.net", "https://api.internal", "https://-x.com", "https://x..com", "https://[x"):
            with self.subTest(url), self.assertRaises(ValueError):
                check_url(url)


if __name__ == "__main__":
    unittest.main()
