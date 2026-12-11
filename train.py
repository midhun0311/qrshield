import re
import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.model_selection import GroupShuffleSplit
from features import clean, features

data = pd.read_csv("data/urls.csv").dropna().drop_duplicates("url")
X = [features(u) for u in data["url"]]
y = (data["type"] != "benign").astype(int).to_numpy()   # 0 = safe, 1 = harmful

# Keep each website entirely in training or entirely in testing
hosts = [re.split(r"[/?#]", clean(u).lower())[0] for u in data["url"]]
split = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=42)
train, test = next(split.split(X, y, hosts))

print("Training... this can take a few minutes.")
model = RandomForestClassifier(n_estimators=50, max_depth=20, min_samples_leaf=5,
                               class_weight="balanced", n_jobs=-1, random_state=42)
model.fit([X[i] for i in train], y[train])

pred = model.predict([X[i] for i in test])
print(classification_report(y[test], pred, target_names=["safe", "harmful"]))
print(confusion_matrix(y[test], pred))
joblib.dump(model, "model.pkl", compress=3)
print("Saved model.pkl")
