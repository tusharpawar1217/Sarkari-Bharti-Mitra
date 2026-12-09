"""Test evaluation dataset"""
from app.evaluation.dataset import evaluation_dataset

print("=" * 70)
print("EVALUATION DATASET STATISTICS")
print("=" * 70)

stats = evaluation_dataset.get_statistics()

print(f"\n📊 Total RAG Cases: {stats['total_rag_cases']}")
print(f"📊 Total Eligibility Cases: {stats['total_eligibility_cases']}")

print(f"\n✅ RAG by Category:")
for cat, count in stats['rag_by_category'].items():
    print(f"   {cat}: {count}")

print(f"\n✅ RAG by Difficulty:")
for diff, count in stats['rag_by_difficulty'].items():
    print(f"   {diff}: {count}")

print(f"\n✅ RAG by Language:")
for lang, count in stats['rag_by_language'].items():
    print(f"   {lang}: {count}")

print(f"\n✅ Eligibility by Category:")
for cat, count in stats['eligibility_by_category'].items():
    print(f"   {cat}: {count}")

print(f"\n✅ Eligibility Edge Cases: {stats['eligibility_edge_cases']}")

print("\n" + "=" * 70)
print("✅ DATASET LOADED SUCCESSFULLY!")
print("=" * 70)
