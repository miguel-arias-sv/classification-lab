"""The classifiers of the lessons, with the settings used on the website."""

from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier

SEED = 0


def one_rule():
    """The simplest classifier that learns anything: one cut. Use it on temperature only."""
    return DecisionTreeClassifier(max_depth=1, random_state=SEED)


def logistic():
    return make_pipeline(StandardScaler(), LogisticRegression())


def knn(k=25):
    # Distances mix degrees and percentages, so put the features on the same scale first.
    return make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=k))


def naive_bayes():
    return GaussianNB()


def tree(depth=3):
    return DecisionTreeClassifier(max_depth=depth, random_state=SEED)


def forest(trees=200, leaf=1):
    return RandomForestClassifier(n_estimators=trees, min_samples_leaf=leaf, random_state=SEED)


def svm(gamma=0.5, C=1.0):
    return make_pipeline(StandardScaler(), SVC(gamma=gamma, C=C))


def boosting(rounds=50):
    return GradientBoostingClassifier(n_estimators=rounds, max_depth=2, random_state=SEED)


MODELS = {
    "Logistic regression": logistic,
    "K-nearest neighbours": knn,
    "Naive Bayes": naive_bayes,
    "Decision tree": tree,
    "Random Forest": forest,
    "Support vector machine": svm,
    "Gradient boosting": boosting,
}


def make_model(name, **settings):
    return MODELS[name](**settings)
