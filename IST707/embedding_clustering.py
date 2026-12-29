"""Fresh portfolio example: cluster word vectors without copying course materials.
Usage: python embedding_clustering.py /path/to/glove.txt words.txt
Obtain GloVe from https://nlp.stanford.edu/projects/glove/ and supply one word per line.
Vectors are not redistributed.
"""
import argparse
import numpy as np
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import normalize

def read_vectors(path, target):
    vectors = {}
    with open(path, encoding="utf-8") as stream:
        for line in stream:
            word, _, values = line.rstrip().partition(" ")
            if word in target:
                vectors[word] = np.fromstring(values, sep=" ")
    return vectors

def main(vectors_path, words_path):
    with open(words_path, encoding="utf-8") as words_file:
        target = {x.strip().lower() for x in words_file if x.strip()}
    found = read_vectors(vectors_path, target)
    words = sorted(found)
    if len(words) < 5:
        raise ValueError("Need at least five provided words with vectors")
    X = normalize(np.stack([found[word] for word in words]))
    reduced = PCA(n_components=min(10, X.shape[0]-1, X.shape[1]), random_state=19).fit_transform(X)
    for label, values in (("full", X), ("pca", reduced)):
        scores = {}
        for k in range(2, min(7, len(words))):
            result = KMeans(n_clusters=k, n_init=10, random_state=19).fit_predict(values)
            if 1 < len(set(result)) < len(words):
                scores[k] = silhouette_score(values, result)
        if not scores:
            print(label, "no valid clustering")
            continue
        k = max(scores, key=scores.get)
        clusters = KMeans(n_clusters=k, n_init=10, random_state=19).fit_predict(values)
        print(f"{label}: k={k}, silhouette={scores[k]:.3f}")
        for j in range(k):
            print(j, ", ".join(w for w, c in zip(words, clusters) if c == j))

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("vectors")
    p.add_argument("words")
    a = p.parse_args()
    main(a.vectors, a.words)
