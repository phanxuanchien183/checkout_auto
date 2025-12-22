import re

NONCE_REGEX = re.compile(r'id="security-nonce"[^>]*value="([^"]+)"', re.IGNORECASE)


def extract_security_nonce(html: str) -> str:
    """
    Tìm input:
    <input type="hidden" id="security-nonce" name="security-nonce" value="...">
    """
    m = NONCE_REGEX.search(html)
    return m.group(1).strip() if m else ""


