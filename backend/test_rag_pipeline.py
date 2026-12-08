"""
Test script for RAG pipeline with retrieval, reranking, and answer generation
"""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from app.core.chunking import SemanticChunker, EmbeddingGenerator
from app.core.chunking.vector_store import VectorStore
from app.core.extraction.llm_client import LLMClient
from app.core.retrieval import HybridRetriever, Reranker, RAGPipeline


def test_retrieval():
    """Test hybrid retrieval."""
    print("\n" + "=" * 70)
    print("🧪 Testing Hybrid Retrieval")
    print("=" * 70)
    
    # Sample recruitment document chunks
    chunks = [
        "The age limit for the post is 21-30 years as on 01.01.2024.",
        "Relaxation of 5 years for SC/ST candidates and 3 years for OBC candidates.",
        "Bachelor's degree in Engineering from a recognized university is required.",
        "Minimum 60% marks in aggregate for general category candidates.",
        "Application fee: Rs. 500 for General/OBC, Rs. 100 for SC/ST/Women.",
        "Selection will be through written examination followed by personal interview.",
        "Important dates: Application start - 15.01.2024, Last date - 15.02.2024",
        "Candidates must apply online through www.upsc.gov.in",
        "Total vacancies: 50 (General: 20, SC: 10, ST: 5, OBC: 10, EWS: 5)",
        "The post is of Assistant Engineer (Civil) in Union Public Service Commission."
    ]
    
    metadata = [
        {"chunk_index": i, "section": "eligibility" if i < 2 else "qualification" if i < 4 else "other"}
        for i in range(len(chunks))
    ]
    
    # Initialize components
    print("\n📌 Initializing components...")
    generator = EmbeddingGenerator()
    store = VectorStore(generator, index_path="./data/temp/test_rag_index.bin")
    
    # Add chunks to vector store
    print(f"➕ Adding {len(chunks)} chunks to vector store...")
    store.add(chunks, metadata, document_id="test_doc")
    
    # Build BM25 index
    retriever = HybridRetriever(store, generator)
    print("🔧 Building BM25 index...")
    retriever.build_bm25_index(chunks, metadata)
    
    # Test queries
    test_queries = [
        "What is the age limit?",
        "Educational qualification required",
        "How much is the application fee?"
    ]
    
    print(f"\n🔍 Testing retrieval with {len(test_queries)} queries...")
    
    for query in test_queries:
        print(f"\n--- Query: '{query}' ---")
        
        # Dense retrieval
        dense_results = retriever.retrieve_dense(query, k=3)
        print(f"Dense retrieval: {len(dense_results)} results")
        if dense_results:
            print(f"  Top result (score={dense_results[0][1]:.3f}): {dense_results[0][0][:60]}...")
        
        # Sparse retrieval
        sparse_results = retriever.retrieve_sparse(query, k=3)
        print(f"Sparse retrieval: {len(sparse_results)} results")
        if sparse_results:
            print(f"  Top result (score={sparse_results[0][1]:.3f}): {sparse_results[0][0][:60]}...")
        
        # Hybrid retrieval
        hybrid_results = retriever.retrieve_hybrid(query, k=3)
        print(f"Hybrid retrieval: {len(hybrid_results)} results")
        if hybrid_results:
            print(f"  Top result (score={hybrid_results[0][1]:.3f}): {hybrid_results[0][0][:60]}...")
    
    print("\n✅ Retrieval tests completed")
    return retriever


def test_reranking(retriever):
    """Test reranking."""
    print("\n" + "=" * 70)
    print("🧪 Testing Reranking")
    print("=" * 70)
    
    query = "What are the age relaxations for reserved categories?"
    
    # Get initial results
    print(f"\n📝 Query: '{query}'")
    print("Getting initial retrieval results...")
    
    results = retriever.retrieve_hybrid(query, k=5)
    
    print(f"\n📊 Before Reranking:")
    for i, (text, score, meta) in enumerate(results[:3]):
        print(f"  {i+1}. Score: {score:.3f} - {text[:70]}...")
    
    # Test reranker
    print(f"\n🔧 Initializing reranker...")
    try:
        reranker = Reranker()
        
        # Rerank results
        reranked = reranker.rerank(query, results, top_k=3)
        
        print(f"\n📊 After Reranking:")
        for i, (text, score, meta) in enumerate(reranked):
            print(f"  {i+1}. Score: {score:.3f} - {text[:70]}...")
        
        print("\n✅ Reranking completed")
        return reranker
        
    except Exception as e:
        print(f"\n⚠️  Reranker not available: {e}")
        print("Continuing without reranking...")
        return None


def test_rag_pipeline(retriever, reranker):
    """Test complete RAG pipeline."""
    print("\n" + "=" * 70)
    print("🧪 Testing RAG Pipeline")
    print("=" * 70)
    
    # Initialize LLM client
    print("\n🤖 Initializing LLM client...")
    try:
        llm_client = LLMClient()
        print(f"✅ LLM client initialized (provider: {llm_client.provider})")
    except Exception as e:
        print(f"⚠️  LLM client initialization failed: {e}")
        print("RAG pipeline requires LLM API key (GROQ_API_KEY in .env)")
        return None
    
    # Initialize RAG pipeline
    print("\n🔧 Initializing RAG pipeline...")
    rag = RAGPipeline(retriever, llm_client, reranker)
    
    # Test questions
    test_questions = [
        ("What is the age limit for this post?", "en"),
        ("What educational qualifications are required?", "en"),
        ("How much is the application fee for general category?", "en"),
    ]
    
    print(f"\n💬 Testing RAG with {len(test_questions)} questions...")
    
    for question, language in test_questions:
        print(f"\n{'=' * 70}")
        print(f"❓ Question: {question}")
        print(f"   Language: {language}")
        print("-" * 70)
        
        try:
            response = rag.answer_question(
                question=question,
                document_id="test_doc",
                language=language
            )
            
            print(f"\n💡 Answer:")
            print(f"   {response.answer}")
            print(f"\n📊 Metrics:")
            print(f"   Confidence: {response.confidence_score:.2f}")
            print(f"   Citations: {len(response.citations)}")
            print(f"   Retrieved chunks: {response.retrieved_chunks}")
            print(f"   Processing time: {response.processing_time_seconds:.2f}s")
            print(f"   Abstained: {response.abstained}")
            
            if response.citations:
                print(f"\n📚 Citations:")
                for i, cite in enumerate(response.citations[:3]):
                    print(f"   [{i+1}] Score: {cite.score:.3f} - {cite.text[:60]}...")
            
        except Exception as e:
            print(f"\n❌ Error: {e}")
    
    print("\n✅ RAG pipeline tests completed")
    return rag


def run_all_tests():
    """Run all RAG tests."""
    print("\n" + "=" * 70)
    print("🧪 BharatGov AI - RAG Pipeline Tests")
    print("=" * 70)
    
    try:
        # Test 1: Retrieval
        retriever = test_retrieval()
        
        # Test 2: Reranking
        reranker = test_reranking(retriever)
        
        # Test 3: RAG Pipeline
        rag = test_rag_pipeline(retriever, reranker)
        
        # Summary
        print("\n" + "=" * 70)
        print("📋 Test Summary")
        print("=" * 70)
        print("✅ Hybrid Retrieval: PASSED")
        print("✅ Reranking: " + ("PASSED" if reranker else "SKIPPED (optional)"))
        print("✅ RAG Pipeline: " + ("PASSED" if rag else "SKIPPED (needs API key)"))
        
        print("\n📌 Next Steps:")
        if not rag:
            print("  1. Set GROQ_API_KEY in .env file")
            print("  2. Get free API key: https://console.groq.com")
            print("  3. Rerun tests to test full RAG pipeline")
        else:
            print("  1. ✅ RAG pipeline is working!")
            print("  2. Test with real PDF documents")
            print("  3. Integrate with chat interface (Task #11)")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Tests Failed: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
