#!/usr/bin/env python3
"""
Validate that previously missing HP concepts are now captured
"""

import sys
sys.path.append('skills')
from hp_knowledge_skill import HPKnowledgeSkill

def test_missing_concepts():
    """Test validation of previously missing HP concepts"""

    print("🔍 Validating Previously Missing HP Concepts")
    print("=" * 60)

    hp_skill = HPKnowledgeSkill()

    # Previously missing concepts that user identified
    missing_concepts = [
        "active trigger",
        "organizational drift",
        "resident pathogens",
        "system-induced error",
        "swiss cheese model",
        "drift",
        "learning teams",
        "event learning teams",
        "SIF",
        "leading indicators",
        "hindsight bias",
        "latent conditions",
        "error traps"
    ]

    print(f"\n🧪 Testing {len(missing_concepts)} Previously Missing Concepts:")
    print("-" * 60)

    found_count = 0
    still_missing = []

    for concept in missing_concepts:
        result = hp_skill.validate_concept(concept)
        status = result['validation_status']
        confidence = result.get('confidence_level', 'unknown')

        if status == "VALIDATED":
            found_count += 1
            status_emoji = "✅"
            print(f"   {status_emoji} {concept:<20} - {status} ({confidence})")

            # Show source for verification
            sources = result.get('source_reference', [])
            if sources:
                print(f"      📚 Sources: {', '.join(sources[:2])}")  # Show first 2 sources

        elif status == "PARTIAL":
            found_count += 0.5
            status_emoji = "⚠️"
            print(f"   {status_emoji} {concept:<20} - {status} ({confidence})")
        else:
            status_emoji = "❌"
            still_missing.append(concept)
            print(f"   {status_emoji} {concept:<20} - {status}")

    print(f"\n📊 VALIDATION RESULTS:")
    print("=" * 60)
    print(f"✅ Found: {int(found_count)}/{len(missing_concepts)} concepts ({int(found_count/len(missing_concepts)*100)}%)")

    if still_missing:
        print(f"❌ Still Missing: {len(still_missing)} concepts")
        for concept in still_missing:
            print(f"   - {concept}")
    else:
        print(f"🎉 All previously missing concepts now captured!")

    # Show improvement stats
    print(f"\n📈 IMPROVEMENT SUMMARY:")
    print("=" * 60)
    print(f"Previous extraction: 14 concepts, 19 definitions")

    # Get current stats
    import json
    with open('data/hp_knowledge_base.json', 'r') as f:
        kb = json.load(f)

    print(f"Enhanced extraction: {len(kb['concepts'])} concepts, {len(kb['definitions'])} definitions")
    improvement = len(kb['concepts']) - 14
    print(f"Improvement: +{improvement} concepts (+{int(improvement/14*100)}%)")

if __name__ == "__main__":
    test_missing_concepts()