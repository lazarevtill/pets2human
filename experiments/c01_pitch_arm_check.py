"""Self-check of research/runs/2026-12-22-c01-pitch-only-arm.json: refit the pitch arms with
scikit-learn's own median imputer, scaler and leave-one-household-out folds. Prints macro-F1 only.

    python -m experiments.c01_pitch_arm_check WAV_DIR
"""
import sys
from pathlib import Path
import numpy as np
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.model_selection import LeaveOneGroupOut, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from experiments import c01_handle_control as c01, c01_pitch_arm as arm

folder = sys.argv[1]
rows, _ = c01.admit(folder)
y = np.array([c01.LABELS.index(r[1]) for r in rows])
home = np.array([r[2] for r in rows])
pitch = np.array([arm.read(Path(folder) / r[0])[1] for r in rows])
model = make_pipeline(SimpleImputer(strategy="median"), StandardScaler(),
                      LogisticRegression(C=1.0, class_weight="balanced", tol=1e-8, max_iter=20000))
for name, cols in (("pitch", [0, 1, 2, 3, 4]), ("without_duration", [0, 1, 2, 4]), ("duration_only", [3])):
    guess = cross_val_predict(model, pitch[:, cols], y, groups=home, cv=LeaveOneGroupOut())
    print(name, round(f1_score(y, guess, average="macro"), 4))
