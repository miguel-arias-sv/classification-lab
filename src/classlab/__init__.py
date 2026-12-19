"""classlab: classification algorithms explained with one question, rain or snow?"""

from .data import FEATURES, LABELS, TEST_WINTERS, TWO_FEATURES, load, split_by_winter
from .evaluate import auc, confusion, metrics, random_folds_score, roc_points, unseen_winters_score
from .models import MODELS, make_model

__version__ = "0.1.0"
__all__ = [
    "FEATURES", "LABELS", "TEST_WINTERS", "TWO_FEATURES", "load", "split_by_winter",
    "auc", "confusion", "metrics", "random_folds_score", "roc_points", "unseen_winters_score",
    "MODELS", "make_model",
]
