import re
import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.model_selection import GroupShuffleSplit
from features import clean

data = pd.read_csv("data/urls.csv").dropna().drop_duplicates("url")
X = [clean(u).lower() for u in data["url"]]
y = (data["type"] != "benign").astype(int).to_numpy()   # 0 = safe, 1 = harmful

# Keep each website entirely in training or entirely in testing
hosts = [re.split(r"[/?#]", clean(u).lower())[0] for u in data["url"]]
split = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=42)
train, test = next(split.split(X, y, hosts))

# Add popular websites as safe examples (training only, so the test links stay the same)
tranco = pd.read_csv("data/tranco.csv", names=["rank", "domain"])["domain"].astype(str).str.lower()
test_hosts = {hosts[i] for i in test}
extra = [d for d in tranco[:100000] if d not in test_hosts]
unseen = [d for d in tranco[100000:110000] if d not in set(hosts)]

print("Training... this can take a few minutes.")
model = make_pipeline(
    TfidfVectorizer(analyzer="char", ngram_range=(3, 5), min_df=5, max_features=100000),
    LogisticRegression(max_iter=1000, class_weight="balanced"))
model.fit([X[i] for i in train] + extra, list(y[train]) + [0] * len(extra))

pred = model.predict([X[i] for i in test])
print(classification_report(y[test], pred, target_names=["safe", "harmful"]))
print(confusion_matrix(y[test], pred))
joblib.dump(model, "model.pkl", compress=3)
print("Saved model.pkl")
if unseen:
    print(f"Unseen popular homepages wrongly flagged: {model.predict(unseen).mean():.1%}")
