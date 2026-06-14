"""
Validation Module - Compare Real vs Synthetic Data
"""
import pandas as pd
import numpy as np
from typing import Dict, Any, List, Tuple, Optional
from scipy import stats
from app.utils import logger


class DataValidator:
    """Validate and compare real vs synthetic datasets."""
    
    def compare_distributions(
        self,
        real_df: pd.DataFrame,
        synthetic_df: pd.DataFrame,
        columns: List[str] = None,
    ) -> Dict[str, Any]:
        """
        Compare distributions of real and synthetic data.
        
        Returns:
            Dictionary with comparison metrics per column
        """
        if columns is None:
            columns = real_df.columns.tolist()
        
        results = {
            "numeric_columns": {},
            "categorical_columns": {},
            "overall_similarity": 0.0,
        }
        
        numeric_scores = []
        categorical_scores = []
        
        for col in columns:
            if col not in synthetic_df.columns:
                continue
            
            if real_df[col].dtype in [np.float64, np.int64, float, int]:
                # Numeric column comparison
                score = self._compare_numeric_distribution(
                    real_df[col].dropna(),
                    synthetic_df[col].dropna(),
                )
                results["numeric_columns"][col] = score
                numeric_scores.append(score["similarity_score"])
                
            else:
                # Categorical column comparison
                score = self._compare_categorical_distribution(
                    real_df[col].dropna(),
                    synthetic_df[col].dropna(),
                )
                results["categorical_columns"][col] = score
                categorical_scores.append(score["similarity_score"])
        
        # Calculate overall similarity
        all_scores = numeric_scores + categorical_scores
        if all_scores:
            results["overall_similarity"] = np.mean(all_scores) * 100
        
        return results
    
    def _compare_numeric_distribution(
        self,
        real: pd.Series,
        synthetic: pd.Series,
    ) -> Dict[str, Any]:
        """Compare numeric distributions using statistical tests."""
        result = {
            "real_mean": float(real.mean()),
            "synthetic_mean": float(synthetic.mean()),
            "real_std": float(real.std()),
            "synthetic_std": float(synthetic.std()),
            "real_median": float(real.median()),
            "synthetic_median": float(synthetic.median()),
        }
        
        # KS Test (Kolmogorov-Smirnov)
        ks_stat, ks_pvalue = stats.ks_2samp(real, synthetic)
        result["ks_test"] = {
            "statistic": float(ks_stat),
            "p_value": float(ks_pvalue),
            "passed": ks_pvalue > 0.05,  # Same distribution if p > 0.05
        }
        
        # T Test (means comparison)
        t_stat, t_pvalue = stats.ttest_ind(real, synthetic)
        result["t_test"] = {
            "statistic": float(t_stat),
            "p_value": float(t_pvalue),
            "passed": t_pvalue > 0.05,
        }
        
        # Similarity score (0-1)
        # Based on KS statistic (lower = more similar)
        result["similarity_score"] = 1.0 - min(ks_stat, 1.0)
        
        return result
    
    def _compare_categorical_distribution(
        self,
        real: pd.Series,
        synthetic: pd.Series,
    ) -> Dict[str, Any]:
        """Compare categorical distributions."""
        real_counts = real.value_counts(normalize=True)
        synthetic_counts = synthetic.value_counts(normalize=True)
        
        result = {
            "real_unique_count": len(real_counts),
            "synthetic_unique_count": len(synthetic_counts),
            "real_top_categories": real_counts.head(5).to_dict(),
            "synthetic_top_categories": synthetic_counts.head(5).to_dict(),
        }
        
        # Chi-square test
        # Align categories
        all_categories = set(real_counts.index) | set(synthetic_counts.index)
        real_aligned = real_counts.reindex(all_categories, fill_value=0)
        synthetic_aligned = synthetic_counts.reindex(all_categories, fill_value=0)
        
        # Scale to counts for chi-square
        min_len = min(len(real), len(synthetic))
        real_scaled = real_aligned * min_len
        synthetic_scaled = synthetic_aligned * min_len
        
        try:
            chi2_stat, chi2_pvalue = stats.chisquare(real_scaled, synthetic_scaled)
            result["chi_square_test"] = {
                "statistic": float(chi2_stat),
                "p_value": float(chi2_pvalue),
                "passed": chi2_pvalue > 0.05,
            }
        except Exception:
            result["chi_square_test"] = {"statistic": None, "p_value": None, "passed": False}
        
        # Jensen-Shannon divergence
        js_div = self._jensen_shannon_divergence(real_aligned.values, synthetic_aligned.values)
        result["js_divergence"] = float(js_div)
        
        # Similarity score
        result["similarity_score"] = 1.0 - js_div
        
        return result
    
    def _jensen_shannon_divergence(self, p: np.ndarray, q: np.ndarray) -> float:
        """Calculate Jensen-Shannon divergence."""
        p = np.asarray(p, dtype=float)
        q = np.asarray(q, dtype=float)
        
        # Normalize
        p = p / p.sum()
        q = q / q.sum()
        
        m = 0.5 * (p + q)
        
        # Avoid log(0)
        p = p + 1e-10
        q = q + 1e-10
        m = m + 1e-10
        
        js = 0.5 * stats.entropy(p, m) + 0.5 * stats.entropy(q, m)
        return np.sqrt(js)  # Jensen-Shannon distance
    
    def compare_correlations(
        self,
        real_df: pd.DataFrame,
        synthetic_df: pd.DataFrame,
    ) -> Dict[str, Any]:
        """Compare correlation matrices."""
        numeric_real = real_df.select_dtypes(include=[np.number])
        numeric_synthetic = synthetic_df.select_dtypes(include=[np.number])
        
        # Common columns
        common_cols = list(set(numeric_real.columns) & set(numeric_synthetic.columns))
        
        if len(common_cols) < 2:
            return {"error": "Not enough numeric columns for correlation comparison"}
        
        real_corr = numeric_real[common_cols].corr()
        synthetic_corr = numeric_synthetic[common_cols].corr()
        
        # Calculate correlation matrix similarity
        corr_diff = np.abs(real_corr.values - synthetic_corr.values)
        mean_diff = np.mean(corr_diff[np.triu_indices(len(corr_diff), k=1)])
        
        result = {
            "real_correlation_matrix": real_corr.to_dict(),
            "synthetic_correlation_matrix": synthetic_corr.to_dict(),
            "mean_absolute_difference": float(mean_diff),
            "correlation_similarity": float((1 - mean_diff) * 100),
        }
        
        return result
    
    def ml_utility_test(
        self,
        real_df: pd.DataFrame,
        synthetic_df: pd.DataFrame,
        target_column: str,
        n_folds: int = 5,
    ) -> Dict[str, Any]:
        """
        Test ML utility: train on synthetic, test on real.
        
        Returns:
            Comparison of model performance
        """
        try:
            from sklearn.model_selection import cross_val_score
            from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
            from sklearn.preprocessing import LabelEncoder
            
            # Prepare data
            X_real = real_df.drop(columns=[target_column])
            y_real = real_df[target_column]
            X_synthetic = synthetic_df.drop(columns=[target_column])
            y_synthetic = synthetic_df[target_column]
            
            # Encode categorical features
            categorical_cols = X_real.select_dtypes(include=['object', 'category']).columns
            label_encoders = {}
            
            for col in categorical_cols:
                le = LabelEncoder()
                X_real[col] = le.fit_transform(X_real[col].astype(str))
                X_synthetic[col] = le.transform(X_synthetic[col].astype(str))
                label_encoders[col] = le
            
            # Encode target if categorical
            if y_real.dtype == 'object':
                target_le = LabelEncoder()
                y_real = target_le.fit_transform(y_real)
                y_synthetic = target_le.transform(y_synthetic)
                is_classification = True
            else:
                is_classification = False
            
            # Model selection
            if is_classification:
                model = RandomForestClassifier(n_estimators=10, random_state=42)
            else:
                model = RandomForestRegressor(n_estimators=10, random_state=42)
            
            # Train on synthetic, test on real
            model.fit(X_synthetic, y_synthetic)
            
            # Cross-validation on real data
            cv_scores = cross_val_score(model, X_real, y_real, cv=n_folds)
            
            result = {
                "train_on": "synthetic",
                "test_on": "real",
                "cv_mean_score": float(cv_scores.mean()),
                "cv_std": float(cv_scores.std()),
                "cv_scores": cv_scores.tolist(),
                "model_type": "RandomForest",
                "n_folds": n_folds,
            }
            
            # Also train on real for comparison
            model.fit(X_real, y_real)
            real_cv_scores = cross_val_score(model, X_real, y_real, cv=n_folds)
            
            result["real_train_cv_mean"] = float(real_cv_scores.mean())
            result["utility_ratio"] = float(cv_scores.mean() / real_cv_scores.mean())
            
            logger.info(f"ML Utility Test: {result['cv_mean_score']:.4f} (synthetic) vs {result['real_train_cv_mean']:.4f} (real)")
            
            return result
            
        except ImportError as e:
            logger.warning(f"sklearn not available: {e}")
            return {"error": "sklearn not available"}
        except Exception as e:
            logger.error(f"ML utility test failed: {e}")
            return {"error": str(e)}
    
    def get_validation_report(
        self,
        real_df: pd.DataFrame,
        synthetic_df: pd.DataFrame,
        target_column: str = None,
    ) -> Dict[str, Any]:
        """
        Generate comprehensive validation report.
        
        Returns:
            Full validation report
        """
        report = {
            "dataset_info": {
                "real_shape": real_df.shape,
                "synthetic_shape": synthetic_df.shape,
                "real_columns": list(real_df.columns),
                "synthetic_columns": list(synthetic_df.columns),
            },
            "distribution_comparison": self.compare_distributions(real_df, synthetic_df),
            "correlation_comparison": self.compare_correlations(real_df, synthetic_df),
        }
        
        if target_column:
            report["ml_utility_test"] = self.ml_utility_test(
                real_df, synthetic_df, target_column
            )
        
        # Overall quality score
        dist_score = report["distribution_comparison"].get("overall_similarity", 0)
        corr_score = report["correlation_comparison"].get("correlation_similarity", 0)
        
        report["overall_quality_score"] = (dist_score + corr_score) / 2
        report["quality_grade"] = self._get_quality_grade(report["overall_quality_score"])
        
        return report
    
    def _get_quality_grade(self, score: float) -> str:
        """Get quality grade from score."""
        if score >= 90:
            return "Excellent"
        elif score >= 75:
            return "Good"
        elif score >= 60:
            return "Fair"
        elif score >= 40:
            return "Poor"
        else:
            return "Very Poor"


# Global validator instance
data_validator = DataValidator()
