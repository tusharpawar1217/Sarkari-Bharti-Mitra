"""
BharatGov AI - Reranker

Cross-encoder reranking for improved retrieval quality.
"""

from typing import List, Tuple, Dict, Optional
from sentence_transformers import CrossEncoder
from loguru import logger

from app.config import settings


class Reranker:
    """
    Rerank retrieved results using a cross-encoder model.
    
    Cross-encoders provide more accurate relevance scores than
    bi-encoders (used in retrieval) but are slower.
    """
    
    def __init__(self, model_name: Optional[str] = None):
        """
        Initialize reranker.
        
        Args:
            model_name: Cross-encoder model name
        """
        self.model_name = model_name or settings.reranker_model
        
        logger.info(f"Initializing reranker: {self.model_name}")
        
        try:
            self.model = CrossEncoder(self.model_name)
            logger.info("✅ Reranker model loaded")
        except Exception as e:
            logger.error(f"❌ Failed to load reranker: {e}")
            self.model = None
    
    def rerank(
        self,
        query: str,
        results: List[Tuple[str, float, Dict]],
        top_k: Optional[int] = None
    ) -> List[Tuple[str, float, Dict]]:
        """
        Rerank results using cross-encoder.
        
        Args:
            query: Query text
            results: List of (text, score, metadata) from retrieval
            top_k: Return top-k results (default: same as input)
        
        Returns:
            Reranked list of (text, new_score, metadata) tuples
        """
        if not results:
            return []
        
        if self.model is None:
            logger.warning("Reranker not available, returning original results")
            return results[:top_k] if top_k else results
        
        top_k = top_k or len(results)
        
        logger.info(f"Reranking {len(results)} results...")
        
        try:
            # Prepare query-document pairs
            pairs = [(query, text) for text, _, _ in results]
            
            # Get reranking scores
            scores = self.model.predict(pairs)
            
            # Combine with metadata
            reranked = [
                (text, float(score), metadata)
                for (text, _, metadata), score in zip(results, scores)
            ]
            
            # Sort by new scores
            reranked.sort(key=lambda x: x[1], reverse=True)
            
            # Return top-k
            reranked = reranked[:top_k]
            
            logger.info(f"✅ Reranked to top-{len(reranked)} results")
            return reranked
            
        except Exception as e:
            logger.error(f"❌ Reranking failed: {e}")
            return results[:top_k]
    
    def get_model_info(self) -> Dict:
        """
        Get reranker model information.
        
        Returns:
            Model details dictionary
        """
        return {
            "model_name": self.model_name,
            "available": self.model is not None
        }


class MMRReranker:
    """
    Maximal Marginal Relevance (MMR) reranking for diversity.
    
    Balances relevance with diversity to avoid redundant results.
    """
    
    def __init__(self, lambda_param: float = 0.5):
        """
        Initialize MMR reranker.
        
        Args:
            lambda_param: Balance between relevance (1.0) and diversity (0.0)
        """
        self.lambda_param = lambda_param
        logger.info(f"MMRReranker initialized (lambda={lambda_param})")
    
    def rerank(
        self,
        query: str,
        results: List[Tuple[str, float, Dict]],
        top_k: int = 5,
        embeddings: Optional[List] = None
    ) -> List[Tuple[str, float, Dict]]:
        """
        Rerank using MMR for diversity.
        
        Args:
            query: Query text
            results: Retrieved results
            top_k: Number of diverse results to return
            embeddings: Precomputed embeddings (optional)
        
        Returns:
            Diversified top-k results
        """
        if not results or len(results) <= top_k:
            return results
        
        logger.info(f"MMR reranking {len(results)} results to top-{top_k}...")
        
        # Simple diversity: select results with minimal text overlap
        selected = []
        remaining = list(results)
        
        # Always include top result
        selected.append(remaining.pop(0))
        
        while len(selected) < top_k and remaining:
            best_idx = 0
            best_score = -1
            
            for idx, (text, score, metadata) in enumerate(remaining):
                # Calculate relevance (original score)
                relevance = score
                
                # Calculate diversity (inverse similarity to selected)
                max_similarity = 0
                for sel_text, _, _ in selected:
                    # Simple Jaccard similarity
                    words1 = set(text.lower().split())
                    words2 = set(sel_text.lower().split())
                    if words1 and words2:
                        similarity = len(words1 & words2) / len(words1 | words2)
                        max_similarity = max(max_similarity, similarity)
                
                diversity = 1 - max_similarity
                
                # MMR score
                mmr_score = (self.lambda_param * relevance + 
                            (1 - self.lambda_param) * diversity)
                
                if mmr_score > best_score:
                    best_score = mmr_score
                    best_idx = idx
            
            selected.append(remaining.pop(best_idx))
        
        logger.info(f"✅ MMR selected {len(selected)} diverse results")
        return selected
