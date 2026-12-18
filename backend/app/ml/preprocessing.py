import os
import joblib
import logging
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
from app.ml.feature_engineering import FeatureEngineer

logger = logging.getLogger(__name__)

class MLPreprocessor:
    """
    Data Cleaning & Feature Scaling Preprocessing Pipeline for FinGuard ML Model.
    - Missing value imputation (median / zero)
    - Feature scaling using StandardScaler
    - Input validation & normalization
    """

    def __init__(self, scaler_path: str = None):
        self.scaler = StandardScaler()
        self.is_fitted = False
        self.scaler_path = scaler_path or os.path.join(os.path.dirname(__file__), 'model', 'scaler_v1.joblib')

    def fit_transform(self, df: pd.DataFrame) -> np.ndarray:
        """Fits scaler on training DataFrame and returns scaled feature array."""
        df_clean = self._clean_dataframe(df)
        scaled_array = self.scaler.fit_transform(df_clean)
        self.is_fitted = True
        self.save_scaler()
        return scaled_array

    def transform(self, df: pd.DataFrame) -> np.ndarray:
        """Transforms input DataFrame using saved/fitted StandardScaler."""
        if not self.is_fitted:
            self.load_scaler()

        df_clean = self._clean_dataframe(df)
        if self.is_fitted:
            return self.scaler.transform(df_clean)
        else:
            # Fallback simple z-score if scaler artifact not found
            logger.warning("StandardScaler fit artifact not found; using identity scaling fallback.")
            return df_clean.values

    def _clean_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        """Ensures all expected feature columns exist, handles NaNs, and converts to numeric."""
        df_clean = df.copy()
        for col in FeatureEngineer.FEATURE_NAMES:
            if col not in df_clean.columns:
                df_clean[col] = 0.0

        df_clean = df_clean[FeatureEngineer.FEATURE_NAMES]
        df_clean = df_clean.fillna(0.0)
        df_clean = df_clean.replace([np.inf, -np.inf], 0.0)
        return df_clean

    def save_scaler(self):
        """Saves fitted StandardScaler to joblib artifact file."""
        os.makedirs(os.path.dirname(self.scaler_path), exist_ok=True)
        joblib.dump(self.scaler, self.scaler_path)

    def load_scaler(self) -> bool:
        """Loads StandardScaler from joblib artifact file if available."""
        if os.path.exists(self.scaler_path):
            try:
                self.scaler = joblib.load(self.scaler_path)
                self.is_fitted = True
                return True
            except Exception as e:
                logger.error(f"Error loading scaler artifact: {e}")
        return False
