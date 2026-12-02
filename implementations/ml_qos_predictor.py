"""
ml_qos_predictor.py
===================
ML-Based QoS & Link Expiration Time (LET) Prediction Module for FANET Cluster Head Selection.

Loads offline Machine Learning Regressors (XGBoost) trained on Phase 5 development seeds
or trains synthetic fallback models. Predicts forward Packet Delivery Ratio (PDR)
and QoS suitability scores for candidate UAV Cluster Heads.
"""

import os
import json
from pathlib import Path
from typing import Optional, Tuple, Dict, Any, Union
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
    Predicts forward Packet Delivery Ratio (PDR) and QoS suitability scores for UAV nodes.
    Supports loading trained Phase 5 XGBoost models or training fallback models.
    """
    def __init__(self, model_type: str = "xgboost", model_path: Optional[str] = None,
                 scaler_path: Optional[str] = None):
        self.model_type = model_type.lower()
        self.scaler = StandardScaler()
        self.is_trained = False
        self.xgb_production_model = None

        # Check if saved production model exists
        default_model_path = os.path.join("models", "xgb_pdr_predictor.json")
        default_scaler_path = os.path.join("models", "scaler.json")

        target_model_path = model_path or (default_model_path if os.path.exists(default_model_path) else None)
        target_scaler_path = scaler_path or (default_scaler_path if os.path.exists(default_scaler_path) else None)

        if target_model_path and target_scaler_path and os.path.exists(target_model_path) and os.path.exists(target_scaler_path):
            self.load_trained_model(target_model_path, target_scaler_path)
        else:
            self._init_fallback_models()

    def _init_fallback_models(self):
        """Initializes fallback regressor instances."""
        if self.model_type == "xgboost":
            if XGB_AVAILABLE:
                self.model = xgb.XGBRegressor(
                    n_estimators=100, learning_rate=0.08, max_depth=5, random_state=42
                )
                self.let_model = xgb.XGBRegressor(
                    n_estimators=100, learning_rate=0.08, max_depth=5, random_state=42
                )
            else:
                self.model = GradientBoostingRegressor(n_estimators=100, learning_rate=0.1, random_state=42)
                self.let_model = GradientBoostingRegressor(n_estimators=100, learning_rate=0.1, random_state=42)
        elif self.model_type == "svr":
            self.model = SVR(kernel='rbf', C=10.0, epsilon=0.05)
            self.let_model = SVR(kernel='rbf', C=10.0, epsilon=0.1)
        elif self.model_type == "hybrid_xgboost_svr":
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
        else:
            self.model = RandomForestRegressor(n_estimators=100, random_state=42)
            self.let_model = RandomForestRegressor(n_estimators=100, random_state=42)

    def load_trained_model(self, model_path: str, scaler_path: str):
        """Loads verified trained XGBoost model and fitted StandardScaler."""
        if not XGB_AVAILABLE:
            raise RuntimeError("XGBoost is required to load the trained model.")

        self.xgb_production_model = xgb.XGBRegressor()
        self.xgb_production_model.load_model(model_path)

        with open(scaler_path, "r", encoding="utf-8") as f:
            params = json.load(f)

        self.scaler = StandardScaler()
        self.scaler.mean_ = np.array(params["mean"], dtype=np.float64)
        self.scaler.scale_ = np.array(params["scale"], dtype=np.float64)
        self.scaler.var_ = np.array(params["var"], dtype=np.float64)
        self.scaler.n_samples_seen_ = np.int64(params["n_samples_seen"])
        self.feature_names = params.get("feature_names", [])

        self.model = self.xgb_production_model
        self.is_trained = True
        print(f"[OK] Loaded production XGBoost model from {model_path} and scaler from {scaler_path}")

    def predict_pdr(self, feature_matrix: np.ndarray) -> np.ndarray:
        """
        Predicts expected forward PDR for given feature matrix.
        Accepts 8-dimensional feature vectors:
          [energy_res, dist_centroid, speed, degree, let_geom, rel_speed, snr_est, hist_pdr]
        """
        if not self.is_trained:
            self.train_offline()

        if self.xgb_production_model is not None:
            # Handle dimension compatibility if passed legacy 10-feature matrix
            if feature_matrix.shape[1] == 10 and len(self.scaler.mean_) == 8:
                # Map 10-feature to 8-feature
                # Legacy: [Norm_X, Norm_Y, Norm_Z, Speed, Energy_Ratio, Degree, SNR, Rel_Speed, Hist_PDR, Kinematic_LET]
                # Target: [energy_res (4), dist_centroid, speed (3), degree (5), let_geom (9), rel_speed (7), snr_est (6), hist_pdr (8)]
                d_centroid = np.linalg.norm(feature_matrix[:, 0:3] - 0.5, axis=1) * 200.0
                X8 = np.column_stack([
                    feature_matrix[:, 4],  # energy_res
                    d_centroid,            # dist_centroid
                    feature_matrix[:, 3],  # speed
                    feature_matrix[:, 5],  # degree
                    feature_matrix[:, 9],  # let_geom
                    feature_matrix[:, 7],  # rel_speed
                    feature_matrix[:, 6],  # snr_est
                    feature_matrix[:, 8]   # hist_pdr
                ])
                X_scaled = self.scaler.transform(X8)
            else:
                X_scaled = self.scaler.transform(feature_matrix)

            preds = self.xgb_production_model.predict(X_scaled)
            return np.clip(preds, 0.0, 1.0)

        # Fallback prediction
        X_scaled = self.scaler.transform(feature_matrix)
        preds = self.model.predict(X_scaled)
        return np.clip(preds, 0.0, 1.0)

    def generate_synthetic_training_data(self, num_samples: int = 3000):
        """Generates synthetic historical FANET training dataset based on 3D kinematics."""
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

        norm_energy = X[:, 4]
        norm_degree = X[:, 5] / 15.0
        norm_snr = np.clip(X[:, 6] / 45.0, 0, 1)
        rel_speed_penalty = np.clip(X[:, 7] / 30.0, 0, 1)
        norm_let = np.clip(X[:, 9] / 60.0, 0, 1)
        norm_pdr = X[:, 8]

        target_qos = (
            0.25 * norm_energy +
            0.20 * norm_degree +
            0.20 * norm_snr +
            0.20 * norm_let -
            0.15 * rel_speed_penalty +
            np.random.normal(0, 0.02, size=num_samples)
        )
        target_qos = np.clip(target_qos, 0.0, 1.0)

        target_let = X[:, 9] * (1.0 - 0.3 * rel_speed_penalty) + np.random.normal(0, 1.5, size=num_samples)
        target_let = np.clip(target_let, 0.0, 100.0)

        return X, target_qos, target_let

    def train_offline(self):
        """Trains the fallback ML QoS & LET predictor models offline."""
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

    def predict_qos_and_let(self, feature_matrix: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """Legacy compatibility method returning (qos_scores, predicted_lets)."""
        if not self.is_trained:
            self.train_offline()

        if self.xgb_production_model is not None:
            qos_preds = self.predict_pdr(feature_matrix)
            # LET is either in feature matrix column 4 (let_geom) or column 9
            if feature_matrix.shape[1] >= 10:
                let_preds = feature_matrix[:, 9]
            elif feature_matrix.shape[1] >= 5:
                let_preds = feature_matrix[:, 4]
            else:
                let_preds = np.full(len(feature_matrix), 15.0)
            return qos_preds, let_preds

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
        """Legacy compatibility method returning QoS suitability scores."""
        qos_preds, _ = self.predict_qos_and_let(feature_matrix)
        return qos_preds
