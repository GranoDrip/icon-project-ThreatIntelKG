from sklearn.neighbors import KNeighborsClassifier
from .base_classifier import BaseClassifier, ModelType
from src.training_evaluation import train_model_cv

class KNNClassifier(BaseClassifier):
    def __init__(self, **params):
        super().__init__(name="KNN", **params)

    def _build_model(self, **params) -> ModelType:
        default_params = {
            "n_neighbors": 9,
            "weights": "distance",
            "n_jobs": -1,
        }
        default_params.update(params)
        return KNeighborsClassifier(**default_params)


if __name__ == "__main__":

    train_model_cv(KNNClassifier, n_neighbors=5)
