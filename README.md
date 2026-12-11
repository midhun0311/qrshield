# QRShield

QRShield checks a link or QR code image for signs of a scam before you open it.

## Features
- Paste a link or upload a QR image
- Coloured verdict with plain reasons (warning rules)
- Machine learning risk score for links that have a path or query
- Reminder to check payee and amount on UPI payment codes

## How to run (Windows, Python 3.14)
```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python app.py
```
Then open http://127.0.0.1:5000

## Files
| File | Purpose |
|---|---|
| `app.py` | Web page, QR reading and final verdict |
| `checks.py` | Warning rules |
| `features.py` | Link cleaning and the first model's features |
| `train.py` | Experiment 1: Random Forest on link features |
| `train2.py` | Experiment 2: character patterns with Logistic Regression |
| `train3.py` | Current model: experiment 2 plus popular websites as safe examples |
| `model.pkl` | Trained model used by the app |

## Results
Measured on 126,275 test links, from websites kept out of the malicious URLs training split.

| Model | Accuracy | Harmful links caught | Safe links wrongly flagged |
|---|---|---|---|
| Random Forest | 78% | 72% | 19% |
| Logistic Regression | 88% | 83% | 9% |
| With popular websites added | 87% | 80% | 10% |

The current model wrongly flagged 9.8% of popular homepages it had not trained on.

## Limitations
- "No warning signs found" does not mean a link is safe.
- The model is not used for plain website names, so a harmful homepage that breaks no rule is missed.
- The trusted list and brand list are small.
- The model learns from a public dataset that may not reflect new scams.
- It does not open pages, follow redirects or verify UPI payees.
- This is a college prototype running a development server, not a production service.

## Data (not included in this repository)
- Malicious URLs dataset from Kaggle, saved as `data/urls.csv` (add the dataset's link and author here)
- Tranco list, https://tranco-list.eu, saved as `data/tranco.csv`

To retrain: `python train3.py`

## Future work
Sandboxed page screenshots, fake login page detection, UPI payee checks, a browser extension or Android app, and community scam reporting.
