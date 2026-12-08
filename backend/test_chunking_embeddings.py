"""
Test script for semantic chunking and embeddings
"""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from app.core.chunking import SemanticChunker, EmbeddingGenerator
from app.core.chunking.vector_store import VectorStore


def test_chunking():
    """Test semantic chunking."""
    print("\n" + "=" * 70)
    print("🧪 Testing Semantic Chunking")
    print("=" * 70)
    
    # Sample recruitment text (multilingual)
    sample_text = """
    Union Public Service Commission (UPSC) invites applications for the post of Assistant Engineer (Civil).
    
    संघ लोक सेवा आयोग (UPSC) सहायक अभियंता (सिविल) के पद के लिए आवेदन आमंत्रित करता है।
    
    Eligibility Criteria:
    Age Limit: 21-30 years as on 01.01.2024
    Relaxation: SC/ST - 5 years, OBC - 3 years, PwBD - 10 years
    
    Educational Qualification:
    Bachelor's Degree in Civil Engineering or equivalent from a recognized university.
    Minimum 60% marks in aggregate.
    
    Selection Process:
    1. Written Examination
    2. Personal Interview
    3. Document Verification
    
    Application Fee:
    General/OBC: Rs. 500/-
    SC/ST/PwBD: Rs. 100/-
    Female Candidates: Rs. 100/-
    
    Important Dates:
    Application Start: 15.01.2024
    Application End: 15.02.2024
    Exam Date: 15.03.2024
    
    How to Apply:
    Candidates must apply online through the official website www.upsc.gov.in
    """
    
    # Initialize chunker
    chunker = SemanticChunker(
        chunk_size=200,  # Small for testing
        chunk_overlap=50,
        min_chunk_size=50
    )
    
    # Chunk the text
    chunks = chunker.chunk_document(sample_text)
    
    print(f"\n✅ Created {len(chunks)} chunks")
    print("\nChunk Preview:")
    for i, chunk in enumerate(chunks[:3]):  # Show first 3
        print(f"\n--- Chunk {i} ---")
        print(f"Length: {chunk.char_count} chars, {chunk.word_count} words")
        print(f"Content: {chunk.content[:100]}...")
    
    # Get statistics
    stats = chunker.get_statistics(chunks)
    print(f"\n📊 Chunking Statistics:")
    for key, value in stats.items():
        print(f"  {key}: {value:.2f}" if isinstance(value, float) else f"  {key}: {value}")
    
    return chunks


def test_embeddings():
    """Test embedding generation."""
    print("\n" + "=" * 70)
    print("🧪 Testing Embedding Generation")
    print("=" * 70)
    
    # Sample texts in multiple languages
    texts = [
        "Union Public Service Commission invites applications",
        "संघ लोक सेवा आयोग आवेदन आमंत्रित करता है",
        "Age limit is 21 to 30 years",
        "Bachelor's degree in Engineering required"
    ]
    
    print(f"\n📝 Generating embeddings for {len(texts)} texts...")
    
    # Initialize embedding generator
    generator = EmbeddingGenerator()
    
    # Get model info
    info = generator.get_model_info()
    print(f"\n📌 Model Information:")
    for key, value in info.items():
        print(f"  {key}: {value}")
    
    # Generate embeddings
    embeddings = generator.encode(texts)
    
    print(f"\n✅ Generated embeddings: shape={embeddings.shape}")
    print(f"   Dimension: {embeddings.shape[1]}")
    print(f"   Data type: {embeddings.dtype}")
    
    # Test similarity
    print(f"\n🔍 Testing Similarity:")
    sim1 = generator.compute_similarity(embeddings[0], embeddings[1])
    sim2 = generator.compute_similarity(embeddings[0], embeddings[2])
    print(f"  English ↔ Hindi: {sim1:.4f}")
    print(f"  Different topics: {sim2:.4f}")
    
    return embeddings


def test_vector_store():
    """Test vector store operations."""
    print("\n" + "=" * 70)
    print("🧪 Testing Vector Store (FAISS)")
    print("=" * 70)
    
    # Initialize components
    generator = EmbeddingGenerator()
    store = VectorStore(generator, index_path="./data/temp/test_index.bin")
    
    # Sample documents
    doc1_texts = [
        "UPSC Assistant Engineer recruitment 2024",
        "Age limit 21-30 years with relaxation",
        "Bachelor's degree in Civil Engineering required"
    ]
    
    doc1_metadata = [
        {"chunk_index": 0, "section": "title"},
        {"chunk_index": 1, "section": "eligibility"},
        {"chunk_index": 2, "section": "qualification"}
    ]
    
    # Add to store
    print(f"\n➕ Adding document...")
    store.add(doc1_texts, doc1_metadata, document_id="doc_001")
    
    # Get stats
    stats = store.get_stats()
    print(f"\n📊 Vector Store Statistics:")
    for key, value in stats.items():
        print(f"  {key}: {value}")
    
    # Search
    print(f"\n🔍 Searching for 'engineering qualification'...")
    results = store.search("engineering qualification", k=3)
    
    print(f"\n✅ Found {len(results)} results:")
    for i, (text, score, meta) in enumerate(results):
        print(f"\n  Result {i+1} (score: {score:.4f}):")
        print(f"    Text: {text[:80]}...")
        print(f"    Section: {meta.get('section', 'N/A')}")
    
    # Save index
    print(f"\n💾 Saving index...")
    store.save()
    print(f"✅ Index saved")
    
    return store


def run_all_tests():
    """Run all tests."""
    print("\n" + "=" * 70)
    print("🧪 BharatGov AI - Chunking & Embeddings Tests")
    print("=" * 70)
    
    try:
        # Test 1: Chunking
        chunks = test_chunking()
        
        # Test 2: Embeddings
        embeddings = test_embeddings()
        
        # Test 3: Vector Store
        store = test_vector_store()
        
        # Summary
        print("\n" + "=" * 70)
        print("✅ All Tests Passed!")
        print("=" * 70)
        print(f"\n📋 Summary:")
        print(f"  ✅ Chunking: {len(chunks)} chunks created")
        print(f"  ✅ Embeddings: {embeddings.shape[0]} vectors generated")
        print(f"  ✅ Vector Store: {store.get_stats()['total_vectors']} vectors indexed")
        
        print(f"\n📌 Next Steps:")
        print(f"  1. Test with real PDF documents")
        print(f"  2. Build RAG retrieval pipeline (Task #9)")
        print(f"  3. Integrate with chat interface (Task #11)")
        
        return True
    
    except Exception as e:
        print(f"\n❌ Test Failed: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
