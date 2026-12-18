import os
import sys
import joblib
import logging
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest

# Ensure backend folder in python path
backend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from app.ml.feature_engineering import FeatureEngineer
from app.ml.preprocessing import MLPreprocessor

logger = logging.getLogger(__name__)

def generate_synthetic_financial_dataset(n_samples: int = 500) -> pd.DataFrame:
    """
    Generates realistic synthetic dataset of normal and anomalous financial invoice transactions
    for training the unsupervised Isolation Forest model.
    """
    np.random.seed(42)

    # 1. Normal Transactions (~90% of dataset)
    n_normal = int(n_samples * 0.90)
    normal_amounts = np.random.gamma(shape=3.0, scale=8000, size=n_normal) + 500  # Rs 1,000 to ~50,000
    normal_taxable = normal_amounts / 1.18
    normal_tax = normal_amounts - normal_taxable
    normal_tax_pct = np.full(n_normal, 18.0) + np.random.normal(0, 0.1, n_normal)
    normal_tax_ratio = normal_tax / normal_amounts
    normal_vendor_count = np.random.poisson(lam=12, size=n_normal) + 1
    normal_dups = np.zeros(n_normal)
    normal_dev = np.random.exponential(scale=0.15, size=n_normal)
    normal_missing = np.random.choice([0, 1], size=n_normal, p=[0.92, 0.08])

    df_normal = pd.DataFrame({
        'transaction_amount': normal_amounts,
        'taxable_amount': normal_taxable,
        'total_tax': normal_tax,
        'tax_percentage': normal_tax_pct,
        'total_tax_ratio': normal_tax_ratio,
        'vendor_invoice_count': normal_vendor_count,
        'duplicate_invoice_count': normal_dups,
        'amount_deviation_vendor_avg': normal_dev,
        'missing_fields_count': normal_missing
    })

    # 2. Anomalous / Outlier Transactions (~10% of dataset)
    n_anomalous = n_samples - n_normal
    anomaly_amounts = np.random.uniform(250000, 1500000, size=n_anomalous)  # Unusually high amounts
    anomaly_taxable = anomaly_amounts * 0.70
    anomaly_tax = anomaly_amounts * 0.45  # Mismatched tax math
    anomaly_tax_pct = np.random.uniform(35, 75, size=n_anomalous)
    anomaly_tax_ratio = np.random.uniform(0.3, 0.6, size=n_anomalous)
    anomaly_vendor_count = np.random.choice([1, 2], size=n_anomalous)
    anomaly_dups = np.random.choice([1, 2, 3], size=n_anomalous)
    anomaly_dev = np.random.uniform(2.5, 8.0, size=n_anomalous)
    anomaly_missing = np.random.choice([2, 3, 4, 5], size=n_anomalous)

    df_anomalous = pd.DataFrame({
        'transaction_amount': anomaly_amounts,
        'taxable_amount': anomaly_taxable,
        'total_tax': anomaly_tax,
        'tax_percentage': anomaly_tax_pct,
        'total_tax_ratio': anomaly_tax_ratio,
        'vendor_invoice_count': anomaly_vendor_count,
        'duplicate_invoice_count': anomaly_dups,
        'amount_deviation_vendor_avg': anomaly_dev,
        'missing_fields_count': anomaly_missing
    })

    df = pd.concat([df_normal, df_anomalous], ignore_index=True)
    df = df.sample(frac=1.0, random_state=42).reset_index(drop=True)
    return df

def train_and_save_isolation_forest(
    n_estimators: int = 100,
    contamination: float = 0.1,
    random_state: int = 42
):
    """
    Trains Isolation Forest model on preprocessed financial dataset and saves joblib artifact.
    """
    print(f"=== FinGuard ML: Training Isolation Forest (n_estimators={n_estimators}, contamination={contamination}) ===")

    model_dir = os.path.join(os.path.dirname(__file__), 'model')
    os.makedirs(model_dir, exist_ok=True)
    model_path = os.path.join(model_dir, 'isolation_forest_v1.joblib')
    scaler_path = os.path.join(model_dir, 'scaler_v1.joblib')

    # 1. Generate Training Data
    df_train = generate_synthetic_financial_dataset(n_samples=600)
    print(f"Generated training dataset shape: {df_train.shape}")

    # 2. Fit Preprocessor / Scaler
    preprocessor = MLPreprocessor(scaler_path=scaler_path)
    X_scaled = preprocessor.fit_transform(df_train)

    # 3. Fit Isolation Forest Model
    iso_forest = IsolationForest(
        n_estimators=n_estimators,
        contamination=contamination,
        random_state=random_state,
        n_jobs=-1
    )
    iso_forest.fit(X_scaled)

    # 4. Save Model Artifact
    joblib.dump(iso_forest, model_path)
    print(f"Model saved successfully to: {model_path}")
    print(f"Scaler saved successfully to: {scaler_path}")

    # 5. Evaluate Anomaly Score Distribution
    decision_scores = iso_forest.decision_function(X_scaled)
    predictions = iso_forest.predict(X_scaled)  # 1 for inlier, -1 for outlier
    num_outliers = sum(1 for p in predictions if p == -1)
    outlier_pct = (num_outliers / len(predictions)) * 100.0

    print("\n--- Training Evaluation Metrics ---")
    print(f"Total Training Samples: {len(predictions)}")
    print(f"Detected Outliers (Anomalies): {num_outliers} ({outlier_pct:.2f}%)")
    print(f"Decision Score Range: Min={decision_scores.min():.4f}, Max={decision_scores.max():.4f}, Mean={decision_scores.mean():.4f}")
    print("========================================================================\n")

    return iso_forest, preprocessor

if __name__ == '__main__':
    train_and_save_isolation_forest()
