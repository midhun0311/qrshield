import re

WORDS = ["login", "verify", "secure", "account", "update", "bank", "free", "offer"]

def clean(url):
    # Remove http:// and www. so the model can't use them as a shortcut
    return re.sub(r"^(https?://)?(www\.)?", "", str(url).strip(), flags=re.I)

def features(url):
    u = clean(url).lower()
    host = re.split(r"[/?#]", u)[0]
    return [len(u), len(host), host.count("."), host.count("-"),
            sum(c.isdigit() for c in host), sum(c.isdigit() for c in u),
            u.count("/"), u.count("?"), u.count("="), u.count("&"),
            u.count("%"), int("@" in u),
            int(bool(re.fullmatch(r"[\d.]+(:\d+)?", host))),
            sum(w in u for w in WORDS)]
