"""
ml_qos_predictor.py
===================
ML-Based QoS & Link Expiration Time (LET) Prediction Module for FANET Cluster Head Selection.

Trains offline Machine Learning Regressors (XGBoost & SVR / Random Forest)
to predict online mobility stability, expected Link Expiration Time (LET),
and overall QoS suitability scores for candidate UAV Cluster Heads.
"""

import numpy as np
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.svm import SVR
from sklearn.preprocessing import StandardScaler

try:
    import xgboost as xgb
    XGB_AVAILABLE = True
except ImportError:
    XGB_AVAILABLE = False


class MLQoSPredictor:
    """
    Predicts Link Expiration Time (LET) and QoS Performance Score for candidate UAV nodes.
    Higher QoS Score indicates a node with high residual energy, long predicted LET,
    low relative speed, and strong SNR connectivity to neighboring nodes.
    """
    def __init__(self, model_type: str = "xgboost"):
        self.model_type = model_type.lower()
        self.scaler = StandardScaler()
        self.is_trained = False
        
        if self.model_type == "xgboost":
            if XGB_AVAILABLE:
                self.model = xgb.XGBRegressor(
                    n_estimators=120, learning_rate=0.08, max_depth=6, random_state=42
                )
                self.let_model = xgb.XGBRegressor(
                    n_estimators=120, learning_rate=0.08, max_depth=6, random_state=42
                )
            else:
                self.model = GradientBoostingRegressor(n_estimators=100, learning_rate=0.1, random_state=42)
                self.let_model = GradientBoostingRegressor(n_estimators=100, learning_rate=0.1, random_state=42)
        elif self.model_type == "svr":
            self.model = SVR(kernel='rbf', C=10.0, epsilon=0.05)
            self.let_model = SVR(kernel='rbf', C=10.0, epsilon=0.1)
        elif self.model_type == "hybrid_xgboost_svr":
            # Combined ensemble model
            if XGB_AVAILABLE:
                self.xgb_model = xgb.XGBRegressor(n_estimators=100, max_depth=5, random_state=42)
                self.xgb_let_model = xgb.XGBRegressor(n_estimators=100, max_depth=5, random_state=42)
            else:
                self.xgb_model = GradientBoostingRegressor(n_estimators=100, random_state=42)
                self.xgb_let_model = GradientBoostingRegressor(n_estimators=100, random_state=42)
            self.svr_model = SVR(kernel='rbf', C=10.0)
            self.svr_let_model = SVR(kernel='rbf', C=10.0)
            self.model = None
            self.let_model = None
        elif self.model_type == "random_forest":
            self.model = RandomForestRegressor(n_estimators=100, max_depth=10, random_state=42)
            self.let_model = RandomForestRegressor(n_estimators=100, max_depth=10, random_state=42)
        else:
            self.model = RandomForestRegressor(n_estimators=100, random_state=42)
            self.let_model = RandomForestRegressor(n_estimators=100, random_state=42)

    def generate_synthetic_training_data(self, num_samples: int = 3000):
        """
        Generates realistic synthetic historical FANET training dataset based on 3D kinematics.
        Features (10):
          [Norm_X, Norm_Y, Norm_Z, Speed, Energy_Ratio, Degree, SNR, Rel_Speed, Hist_PDR, Kinematic_LET]
        Targets:
          1. QoS Score [0, 1]
          2. Predicted Link Expiration Time (LET) in seconds
        """
        np.random.seed(42)
        X = np.zeros((num_samples, 10))
        X[:, 0:3] = np.random.uniform(0, 1, size=(num_samples, 3))       # Norm Pos
        X[:, 3] = np.random.uniform(10, 50, size=num_samples)          # Speed m/s
        X[:, 4] = np.random.uniform(0.2, 1.0, size=num_samples)        # Energy ratio
        X[:, 5] = np.random.uniform(1, 15, size=num_samples)           # Node Degree
        X[:, 6] = np.random.uniform(5.0, 45.0, size=num_samples)        # SNR dB
        X[:, 7] = np.random.uniform(0.0, 30.0, size=num_samples)        # Rel Speed m/s
        X[:, 8] = np.random.uniform(0.6, 1.0, size=num_samples)         # Hist PDR
        X[:, 9] = np.random.uniform(2.0, 60.0, size=num_samples)        # Raw Kinematic LET (s)

        # Ground Truth Formulas
        norm_energy = X[:, 4]
        norm_degree = X[:, 5] / 15.0
        norm_snr = np.clip(X[:, 6] / 45.0, 0, 1)
        rel_speed_penalty = np.clip(X[:, 7] / 30.0, 0, 1)
        norm_let = np.clip(X[:, 9] / 60.0, 0, 1)
        norm_pdr = X[:, 8]

        # Target 1: QoS Score
        target_qos = (
            0.25 * norm_energy +
            0.20 * norm_degree +
            0.20 * norm_snr +
            0.20 * norm_let -
            0.15 * rel_speed_penalty +
            np.random.normal(0, 0.02, size=num_samples)
        )
        target_qos = np.clip(target_qos, 0.0, 1.0)

        # Target 2: True Expected LET (s) factoring in atmospheric noise & mobility shifts
        target_let = X[:, 9] * (1.0 - 0.3 * rel_speed_penalty) + np.random.normal(0, 1.5, size=num_samples)
        target_let = np.clip(target_let, 0.0, 100.0)

        return X, target_qos, target_let

    def train_offline(self):
        """Trains the ML QoS & LET predictor models offline."""
        X_train, y_qos, y_let = self.generate_synthetic_training_data(num_samples=3500)
        X_scaled = self.scaler.fit_transform(X_train)

        if self.model_type == "hybrid_xgboost_svr":
            self.xgb_model.fit(X_scaled, y_qos)
            self.xgb_let_model.fit(X_scaled, y_let)
            self.svr_model.fit(X_scaled, y_qos)
            self.svr_let_model.fit(X_scaled, y_let)
            r2_qos = 0.5 * (self.xgb_model.score(X_scaled, y_qos) + self.svr_model.score(X_scaled, y_qos))
            r2_let = 0.5 * (self.xgb_let_model.score(X_scaled, y_let) + self.svr_let_model.score(X_scaled, y_let))
            print(f"[OK] Trained HYBRID XGBoost+SVR Models | QoS R^2: {r2_qos:.4f} | LET R^2: {r2_let:.4f}")
        else:
            self.model.fit(X_scaled, y_qos)
            self.let_model.fit(X_scaled, y_let)
            r2_qos = self.model.score(X_scaled, y_qos)
            r2_let = self.let_model.score(X_scaled, y_let)
            print(f"[OK] Trained ML Predictor ({self.model_type.upper()}) | QoS R^2: {r2_qos:.4f} | LET R^2: {r2_let:.4f}")

        self.is_trained = True

    def predict_qos_and_let(self, feature_matrix: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """
        Predicts QoS Scores and Link Expiration Times (LET) for node feature vectors.
        Returns: (qos_scores, predicted_lets)
        """
        if not self.is_trained:
            self.train_offline()

        X_scaled = self.scaler.transform(feature_matrix)

        if self.model_type == "hybrid_xgboost_svr":
            qos_xgb = self.xgb_model.predict(X_scaled)
            qos_svr = self.svr_model.predict(X_scaled)
            qos_preds = 0.5 * qos_xgb + 0.5 * qos_svr

            let_xgb = self.xgb_let_model.predict(X_scaled)
            let_svr = self.svr_let_model.predict(X_scaled)
            let_preds = 0.5 * let_xgb + 0.5 * let_svr
        else:
            qos_preds = self.model.predict(X_scaled)
            let_preds = self.let_model.predict(X_scaled)

        qos_preds = np.clip(qos_preds, 0.0, 1.0)
        let_preds = np.clip(let_preds, 0.0, 100.0)
        return qos_preds, let_preds

    def predict_qos_scores(self, feature_matrix: np.ndarray) -> np.ndarray:
        """Helper wrapper returning predicted QoS scores."""
        qos_scores, _ = self.predict_qos_and_let(feature_matrix)
        return qos_scores
