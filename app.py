import cv2
import numpy as np
from flask import Flask, request, render_template_string
import joblib
from checks import check_link
from features import clean

TRUSTED = {"google.com", "youtube.com", "amazon.in", "flipkart.com", "paytm.com",
           "phonepe.com", "wikipedia.org", "github.com", "microsoft.com"}

model = joblib.load("model.pkl")
app = Flask(__name__)
def risky_parts(text, top=5):
    # Each text piece's contribution = its value in this link x the model's weight
    vec, clf = model[0], model[1]
    row = vec.transform([text])
    names = vec.get_feature_names_out()
    scores = zip(row.indices, row.data * clf.coef_[0][row.indices])
    best = sorted(scores, key=lambda x: x[1], reverse=True)[:top]
    return [names[i] for i, s in best if s > 0]

app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

PAGE = """<!doctype html><meta name="viewport" content="width=device-width,initial-scale=1">
<title>QRShield</title>
<style>body{font-family:Verdana,sans-serif;max-width:34rem;margin:2rem auto;padding:0 1rem;background:#eef3f8;color:#14263d}
input,button{font:inherit;width:100%;box-sizing:border-box;padding:.7rem;margin:.4rem 0}
button{background:#14263d;color:#fff;border:0}p,li{overflow-wrap:anywhere}</style>
<h1>QRShield</h1><p>Check a QR code or link before you open it.</p>
<form method="post" enctype="multipart/form-data">
<label>Paste a link<input name="link"></label>
<label>Or upload a QR image<input type="file" name="qr" accept="image/*"></label>
<button>Check</button></form>
{% if error %}<p>{{ error }}</p>{% endif %}
{% if verdict %}
{% set color = {"Dangerous":"#b42318","Suspicious":"#a15c00"}.get(verdict,"#1b7a43") %}
<h2 style="background:{{ color }};color:#fff;padding:1rem">{{ verdict }}</h2><p>{{ link }}</p>
<ul>{% for r in reasons if not r.startswith(("Machine", "Text pieces")) %}<li>{{ r }}</li>{% endfor %}</ul>
<details><summary>More details</summary>
{% for r in reasons if r.startswith(("Machine", "Text pieces")) %}<p>{{ r }}</p>{% endfor %}</details>{% endif %}"""

@app.route("/", methods=["GET", "POST"])
def home():
    data = {}
    if request.method == "POST":
        link = request.form.get("link", "").strip()
        file = request.files.get("qr")
        if file and file.filename:
            img = cv2.imdecode(np.frombuffer(file.read(), np.uint8), cv2.IMREAD_COLOR)
            link = cv2.QRCodeDetector().detectAndDecode(img)[0] if img is not None else ""
        if link:
            verdict, reasons = check_link(link)
            # The model is unreliable on plain homepages, so only use it for links with a path
            path = clean(link).partition("/")[2]
            home = not path and "?" not in link and "#" not in link
            if home and clean(link).lower().rstrip("/") in TRUSTED and not reasons:
                reasons.append("This is the homepage of a website on our trusted list.")
            elif home:
                reasons.append("Only a website name was given, so the machine learning score was not used.")
            elif not link.lower().startswith("upi:"):
                risk = model.predict_proba([clean(link).lower()])[0][1]
                reasons.append(f"Machine learning risk score: {risk:.0%}")
                parts = risky_parts(clean(link).lower())
                if risk >= 0.5 and parts:
                    reasons.append("Text pieces that raised the score: " + ", ".join(f"'{p}'" for p in parts))
                if risk >= 0.8 and verdict != "Dangerous":
                    verdict = "Dangerous"
                elif risk >= 0.5 and verdict == "No warning signs found":
                    verdict = "Suspicious"
            data = dict(link=link, verdict=verdict, reasons=reasons)
        else:
            data = dict(error="No link found. Paste one or upload a clearer QR image.")
    return render_template_string(PAGE, **data)

if __name__ == "__main__":
    app.run(debug=True)
