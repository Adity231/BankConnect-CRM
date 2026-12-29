
import pandas as pd
import joblib
from pathlib import Path

from sklearn.model_selection import (
    train_test_split,
    cross_val_score,
    StratifiedKFold
)

from sklearn.preprocessing import (
    OneHotEncoder,
    StandardScaler
)

from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix
)

# =========================
# FILE PATHS
# =========================

BASE_DIR = Path(__file__).resolve().parent

DATA_PATH = BASE_DIR / "data" / "Churn_Modelling.csv"

MODEL_DIR = BASE_DIR / "models"

MODEL_DIR.mkdir(parents=True, exist_ok=True)

# =========================
# LOAD DATA
# =========================

df = pd.read_csv(DATA_PATH)

# Exclude identifiers and gender
features = [
    "CreditScore",
    "Geography",
    "Age",
    "Tenure",
    "Balance",
    "NumOfProducts",
    "HasCrCard",
    "IsActiveMember",
    "EstimatedSalary"
]

X = df[features]
y = df["Exited"]

# =========================
# TRAIN-TEST SPLIT
# =========================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

numerical_features = [
    "CreditScore",
    "Age",
    "Tenure",
    "Balance",
    "NumOfProducts",
    "HasCrCard",
    "IsActiveMember",
    "EstimatedSalary"
]

categorical_features = ["Geography"]


def make_preprocessor():

    return ColumnTransformer(
        transformers=[
            (
                "num",
                StandardScaler(),
                numerical_features
            ),
            (
                "cat",
                OneHotEncoder(handle_unknown="ignore"),
                categorical_features
            )
        ]
    )


# =========================
# DEFINE MODELS
# =========================

models = {

    "Logistic Regression": LogisticRegression(
        max_iter=1000,
        class_weight="balanced",
        random_state=42
    ),

    "Random Forest": RandomForestClassifier(
        n_estimators=200,
        max_depth=12,
        min_samples_leaf=5,
        class_weight="balanced",
        random_state=42,
        n_jobs=-1
    )
}

results = []
trained_models = {}

cv = StratifiedKFold(
    n_splits=5,
    shuffle=True,
    random_state=42
)

# =========================
# TRAIN AND COMPARE
# =========================

for name, model in models.items():

    print(f"\nTraining {name}...")

    pipeline = Pipeline([
        ("preprocessor", make_preprocessor()),
        ("classifier", model)
    ])

    cv_scores = cross_val_score(
        pipeline,
        X_train,
        y_train,
        cv=cv,
        scoring="roc_auc"
    )

    pipeline.fit(X_train, y_train)

    trained_models[name] = pipeline

    results.append({
        "Model": name,
        "CV_ROC_AUC": cv_scores.mean()
    })

    print(
        f"Cross-validation ROC-AUC: "
        f"{cv_scores.mean():.4f}"
    )

# =========================
# SELECT BEST MODEL
# =========================

results_df = pd.DataFrame(results)

best_name = results_df.loc[
    results_df["CV_ROC_AUC"].idxmax(),
    "Model"
]

best_model = trained_models[best_name]

# =========================
# TEST SET EVALUATION
# =========================

for name, pipeline in trained_models.items():

    predictions = pipeline.predict(X_test)

    probabilities = pipeline.predict_proba(
        X_test
    )[:, 1]

    mask = results_df["Model"] == name

    results_df.loc[mask, "Accuracy"] = (
        accuracy_score(y_test, predictions)
    )

    results_df.loc[mask, "Precision"] = (
        precision_score(
            y_test, predictions, zero_division=0
        )
    )

    results_df.loc[mask, "Recall"] = (
        recall_score(
            y_test, predictions, zero_division=0
        )
    )

    results_df.loc[mask, "F1_Score"] = (
        f1_score(
            y_test, predictions, zero_division=0
        )
    )

    results_df.loc[mask, "ROC_AUC"] = (
        roc_auc_score(y_test, probabilities)
    )

# =========================
# SAVE RESULTS
# =========================

results_df.to_csv(
    MODEL_DIR / "model_performance.csv",
    index=False
)

joblib.dump(
    best_model,
    MODEL_DIR / "churn_model.pkl"
)

joblib.dump(
    features,
    MODEL_DIR / "features.pkl"
)

joblib.dump(
    best_name,
    MODEL_DIR / "model_name.pkl"
)

cm = confusion_matrix(
    y_test,
    best_model.predict(X_test)
)

pd.DataFrame(
    cm,
    index=["Actual Retained", "Actual Churned"],
    columns=["Predicted Retained", "Predicted Churned"]
).to_csv(
    MODEL_DIR / "confusion_matrix.csv"
)

print("\nMODEL PERFORMANCE")
print(results_df.round(4).to_string(index=False))

print("\nBest Model:", best_name)

print("\nConfusion Matrix:")
print(cm)

print("\nModel saved successfully!")
