from sklearn.tree import DecisionTreeClassifier
from .base_classifier import BaseClassifier, ModelType
from src.training_evaluation import train_model_cv
from src.utils import RANDOM_STATE


class ID3Classifier(BaseClassifier):
    def __init__(self, **params):
        super().__init__(name="ID3", **params)

    def _build_model(self, **params) -> ModelType:
        default_params = {
            "criterion": "entropy",
            "random_state": RANDOM_STATE,
        }
        default_params.update(params)
        return DecisionTreeClassifier(**default_params)


if __name__ == "__main__":
    
    train_model_cv(ID3Classifier)