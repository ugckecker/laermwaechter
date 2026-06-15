"""
LärmWächter — ML-Training (TASK-0603)

Lädt gelabelte Events aus der SQLite-DB, trainiert einen RandomForest,
evaluiert mit Kreuzvalidierung und speichert das Modell als ml/model.pkl.

Starten:
    python ml/train_model.py
    python ml/train_model.py --min-samples 5   # Schwelle für genug Daten
    python ml/train_model.py --report           # Detaillierter Bericht
"""

from __future__ import annotations

import argparse
import json
import pickle
import sys
from pathlib import Path

ROOT    = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "backend" / "laermwaechter.db"
MODEL_PATH = Path(__file__).resolve().parent / "model.pkl"

FEATURE_KEYS = ["db_max", "db_avg", "impulsiveness", "duration_s", "hour"]


def _require_sklearn():
    try:
        import sklearn  # noqa: F401
    except ImportError:
        print("scikit-learn nicht installiert.")
        print("Installieren: pip install scikit-learn")
        sys.exit(1)


def load_dataset(min_samples: int = 10) -> tuple[list, list]:
    sys.path.insert(0, str(ROOT / "backend"))
    from sqlmodel import create_engine, Session, select
    from app.db.models import Event

    engine = create_engine(f"sqlite:///{DB_PATH}", echo=False)
    with Session(engine) as session:
        events = session.exec(
            select(Event)
            .where(Event.human_label.isnot(None))
            .where(Event.review_status == "reviewed")
        ).all()

    X, y = [], []
    skipped = 0
    for e in events:
        try:
            feats = json.loads(e.features_json) if e.features_json else {}
        except Exception:
            feats = {}
        if not feats:
            skipped += 1
            continue
        X.append([feats.get(k, 0.0) for k in FEATURE_KEYS])
        y.append(e.human_label)

    if skipped:
        print(f"[WARN] {skipped} Events ohne Features übersprungen.")

    return X, y


def train(min_samples: int = 10, detailed_report: bool = False):
    _require_sklearn()

    from sklearn.ensemble import RandomForestClassifier
    from sklearn.model_selection import cross_val_score, train_test_split
    from sklearn.metrics import classification_report, accuracy_score

    X, y = load_dataset()
    n = len(X)
    classes = sorted(set(y))

    print(f"Dataset: {n} gelabelte Events, {len(classes)} Klassen")

    if n < min_samples:
        print(f"\nZu wenige Daten (min. {min_samples} benötigt).")
        print("Nächste Schritte:")
        print("  1. Simulator starten:  python sensors/simulator.py --events 20")
        print("  2. Events labeln über: PATCH /events/{id}/label")
        print("  3. Dieses Script erneut ausführen.")
        return False

    print(f"Features:  {FEATURE_KEYS}")
    print(f"Klassen:   {classes}\n")

    model = RandomForestClassifier(
        n_estimators=100,
        max_depth=None,
        min_samples_leaf=1,
        random_state=42,
        class_weight="balanced",
    )

    # Kreuzvalidierung
    cv_folds = min(5, min(classes.count(c) for c in classes) if n >= 10 else 2)
    cv_folds = max(2, cv_folds)
    cv_scores = cross_val_score(model, X, y, cv=cv_folds, scoring="accuracy")
    print(f"Kreuzvalidierung ({cv_folds}-fold):")
    print(f"  Accuracy: {cv_scores.mean():.2%} ± {cv_scores.std():.2%}")

    # Train/Test Split
    if n >= 20:
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42,
            stratify=y if len(classes) > 1 else None,
        )
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)
        print(f"\nTest-Accuracy ({len(X_test)} Samples): {accuracy_score(y_test, y_pred):.2%}")
        if detailed_report:
            print("\nKlassifikationsbericht:")
            print(classification_report(y_test, y_pred, zero_division=0))
    else:
        model.fit(X, y)
        print("(Kein Test-Split: zu wenige Daten)")

    # Feature Importance
    model.fit(X, y)  # finales Modell auf allen Daten
    print("\nFeature Importance:")
    for name, imp in sorted(zip(FEATURE_KEYS, model.feature_importances_),
                             key=lambda x: -x[1]):
        bar = "#" * int(imp * 30)
        print(f"  {name:18} {imp:.3f}  {bar}")

    # Modell speichern
    MODEL_PATH.parent.mkdir(exist_ok=True)
    payload = {"model": model, "feature_keys": FEATURE_KEYS, "classes": classes}
    with open(MODEL_PATH, "wb") as f:
        pickle.dump(payload, f)
    print(f"\nModell gespeichert: {MODEL_PATH}")
    return True


def main():
    parser = argparse.ArgumentParser(description="LärmWächter ML-Training")
    parser.add_argument("--min-samples", type=int, default=10,
                        help="Mindestanzahl gelabelter Events (default: 10)")
    parser.add_argument("--report", action="store_true",
                        help="Detaillierten Klassifikationsbericht ausgeben")
    args = parser.parse_args()
    train(min_samples=args.min_samples, detailed_report=args.report)


if __name__ == "__main__":
    main()
