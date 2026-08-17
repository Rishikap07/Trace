import numpy as np
from typing import List, Dict, Any

try:
    import faiss
except ImportError:
    faiss = None

class DensitySimilarityEngine:
    def __init__(self):
        pass

    def get_similar_clusters(self, current_vector: List[float], history_vectors: List[List[float]], history_metadata: List[Dict[str, Any]], top_k: int = 5) -> List[Dict[str, Any]]:
        """
        Find top_k similar failures using FAISS or numpy cosine similarity fallback.
        """
        if not history_vectors or not history_metadata:
            return []

        # Convert to numpy arrays
        curr_arr = np.array(current_vector, dtype=np.float32).reshape(1, -1)
        hist_arr = np.array(history_vectors, dtype=np.float32)

        # Ensure correct dimensions
        if curr_arr.shape[1] != hist_arr.shape[1]:
            # pad or truncate if dimensions mismatch
            dim = hist_arr.shape[1]
            if curr_arr.shape[1] < dim:
                curr_arr = np.pad(curr_arr, ((0, 0), (0, dim - curr_arr.shape[1])))
            else:
                curr_arr = curr_arr[:, :dim]

        n_samples = hist_arr.shape[0]
        actual_k = min(top_k, n_samples)

        # 1. FAISS Method
        if faiss is not None:
            try:
                dimension = hist_arr.shape[1]
                # L2 distance index
                index = faiss.IndexFlatL2(dimension)
                index.add(hist_arr)
                distances, indices = index.search(curr_arr, actual_k)
                
                results = []
                for dist, idx in zip(distances[0], indices[0]):
                    if idx < 0 or idx >= n_samples:
                        continue
                    meta = history_metadata[idx]
                    # Map L2 distance to a percentage similarity (heuristic)
                    # L2 distance of 0 is 100% similarity
                    sim_percentage = max(0.0, min(100.0, 100.0 - (float(dist) * 10.0)))
                    results.append({
                        **meta,
                        "similarity_score": sim_percentage
                    })
                return results
            except Exception as e:
                print(f"FAISS search failed, falling back to numpy: {e}")

        # 2. Numpy Cosine Similarity Fallback
        # Normalize vectors for Cosine Similarity
        curr_norm = np.linalg.norm(curr_arr)
        hist_norms = np.linalg.norm(hist_arr, axis=1)

        # Avoid divide by zero
        curr_norm = max(curr_norm, 1e-9)
        hist_norms[hist_norms == 0] = 1e-9

        # Dot product
        dot_products = np.dot(hist_arr, curr_arr.T).flatten()
        similarities = dot_products / (hist_norms * curr_norm)

        # Sort descending
        top_indices = np.argsort(similarities)[::-1][:actual_k]

        results = []
        for idx in top_indices:
            meta = history_metadata[idx]
            sim_score = float(similarities[idx])
            # Map cosine similarity (-1 to 1) to percentage (0% to 100%)
            sim_percentage = ((sim_score + 1.0) / 2.0) * 100.0
            results.append({
                **meta,
                "similarity_score": sim_percentage
            })

        return results

def find_neighbors(current_vector: List[float], history_vectors: List[List[float]], history_metadata: List[Dict[str, Any]], top_k: int = 5) -> List[Dict[str, Any]]:
    engine = DensitySimilarityEngine()
    return engine.get_similar_clusters(current_vector, history_vectors, history_metadata, top_k)