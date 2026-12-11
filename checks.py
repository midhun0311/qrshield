import ipaddress
from urllib.parse import urlparse

BRANDS = ["paytm", "google", "amazon", "flipkart", "phonepe", "paypal"]

def check_link(text):
    text = text.strip()
    if text.lower().startswith("upi:"):
        return "Suspicious", ["This is a UPI payment code. Check the payee name and amount before paying."]
    try:
        url = urlparse(text if "://" in text else "http://" + text)
        host = url.hostname or ""
    except ValueError:
        return "Suspicious", ["The link is badly formed."]
    score, reasons = 0, []

    def flag(points, why):
        nonlocal score
        score += points
        reasons.append(why)

    try:
        ipaddress.ip_address(host)
        flag(3, "Uses a number (IP address) instead of a website name.")
    except ValueError:
        pass
    if "://" in text and url.scheme == "http":
        flag(1, "Not using HTTPS.")
    if "@" in url.netloc:
        flag(3, "Has '@', which can hide the real destination.")
    if "xn--" in host:
        flag(2, "Uses special characters that can imitate other letters.")
    if host.count(".") >= 4:
        flag(1, "Has unusually many subdomains.")
    for b in BRANDS:
        official = any(host == d or host.endswith("." + d) for d in (b + ".com", b + ".in"))
        if b in host and not official:
            flag(3, f"Mentions '{b}' but is not on {b}.com or {b}.in.")

    verdict = "Dangerous" if score >= 3 else "Suspicious" if score else "No warning signs found"
    return verdict, reasons
