#!/usr/bin/env python3
"""
Test script for HP Knowledge Skill - validate concept extraction and validation
"""

import sys
sys.path.append('skills')
from hp_knowledge_skill import HPKnowledgeSkill

def test_concept_validation():
    """Test concept validation with various HP terms"""

    print("🧪 Testing HP Knowledge Skill Concept Validation")
    print("=" * 60)

    hp_skill = HPKnowledgeSkill()

    # Test concepts that should be found
    test_concepts = [
        "human performance",
        "situational awareness",
        "error precursors",
        "latent conditions",
        "organizational drift",
        "performance modes",
        "hindsight bias",
        "error prevention",
        "risk perception",
        "active trigger",
        "SIF",
        "leading indicators"
    ]

    print("\n📚 Testing Known HP Concepts:")
    for concept in test_concepts:
        result = hp_skill.validate_concept(concept)
        status = result['validation_status']
        confidence = result.get('confidence_level', 'unknown')

        status_emoji = "✅" if status == "VALIDATED" else "⚠️" if status == "PARTIAL" else "❌"
        print(f"   {status_emoji} {concept:<20} - {status} ({confidence})")

        if status == "VALIDATED" and 'descriptions' in result:
            desc = result['descriptions'][0] if result['descriptions'] else "No description"
            preview = desc[:100].replace('\n', ' ') + "..." if len(desc) > 100 else desc
            print(f"      Preview: {preview}")

    # Test concepts that shouldn't be found
    print("\n❓ Testing Non-HP Concepts (should be NOT_FOUND):")
    non_hp_concepts = ["quantum physics", "cooking techniques", "astronomy"]

    for concept in non_hp_concepts:
        result = hp_skill.validate_concept(concept)
        status = result['validation_status']
        status_emoji = "✅" if status == "NOT_FOUND" else "❌"
        print(f"   {status_emoji} {concept:<20} - {status}")

def show_knowledge_summary():
    """Display summary of extracted knowledge"""

    print("\n📊 Knowledge Base Summary:")
    print("=" * 60)

    import json
    try:
        with open('data/hp_knowledge_base.json', 'r') as f:
            kb = json.load(f)

        print(f"📝 Concepts: {len(kb['concepts'])}")
        print(f"📖 Definitions: {len(kb['definitions'])}")
        print(f"🎯 Principles: {len(kb['principles'])}")
        print(f"📚 Source Documents: {len(kb['source_documents'])}")

        print("\n🔍 Sample Concepts Found:")
        for i, concept in enumerate(list(kb['concepts'].keys())[:5]):
            sources = len(kb['concepts'][concept]['sources'])
            descriptions = len(kb['concepts'][concept]['descriptions'])
            print(f"   {i+1}. {concept} ({sources} sources, {descriptions} descriptions)")

        print("\n📖 Sample Definitions:")
        for i, (term, defs) in enumerate(list(kb['definitions'].items())[:3]):
            print(f"   {i+1}. {term}: {defs[0]['definition'][:100]}...")

    except FileNotFoundError:
        print("❌ Knowledge base file not found. Run HP Knowledge Skill first.")

if __name__ == "__main__":
    show_knowledge_summary()
    test_concept_validation()