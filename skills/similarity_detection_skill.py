#!/usr/bin/env python3
"""
Similarity Detection Skill - Detects similar slides to reuse explanations and maintain consistency
"""

import re
import json
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from difflib import SequenceMatcher

@dataclass
class SimilarityMatch:
    """Represents a similarity match between slides"""
    slide1_id: str
    slide2_id: str
    similarity_score: float
    match_type: str  # "identical", "similar", "concept_match"
    shared_concepts: List[str]
    confidence: float
    can_reuse_explanation: bool

@dataclass
class ProcessedSlide:
    """Represents a slide that has already been processed"""
    slide_id: str
    module: str
    slide_number: int
    header: str
    content: str
    facilitator_notes: str
    key_concepts: List[str]
    explanation: str
    examples: List[str]
    processing_timestamp: str

class SimilarityDetectionSkill:
    def __init__(self, processed_slides_db: str = "data/processed_slides.json"):
        self.processed_slides_db = Path(processed_slides_db)
        self.processed_slides: List[ProcessedSlide] = []
        self._load_processed_slides()

        # Similarity thresholds
        self.thresholds = {
            'identical': 0.95,      # Virtually identical content
            'similar': 0.75,        # Similar enough to reuse explanation
            'concept_match': 0.6    # Similar concepts, adapt explanation
        }

    def _load_processed_slides(self):
        """Load previously processed slides from database"""
        if self.processed_slides_db.exists():
            try:
                with open(self.processed_slides_db, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.processed_slides = [ProcessedSlide(**slide) for slide in data]
                print(f"📚 Loaded {len(self.processed_slides)} previously processed slides")
            except Exception as e:
                print(f"⚠️  Warning: Could not load processed slides: {e}")
                self.processed_slides = []
        else:
            print("📝 No previous slides found - starting fresh")
            self.processed_slides = []

    def save_processed_slide(self, slide: ProcessedSlide):
        """Save a newly processed slide to the database"""
        self.processed_slides.append(slide)
        self._save_to_file()

    def _save_to_file(self):
        """Save processed slides to file"""
        try:
            # Ensure the directory exists
            self.processed_slides_db.parent.mkdir(parents=True, exist_ok=True)

            data = [slide.__dict__ for slide in self.processed_slides]
            with open(self.processed_slides_db, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"⚠️  Warning: Could not save processed slides: {e}")

    def find_similar_slides(self, current_slide: Dict) -> List[SimilarityMatch]:
        """Find slides similar to the current one"""

        if not self.processed_slides:
            return []

        matches = []
        current_id = self._generate_slide_id(current_slide)

        print(f"🔍 Checking similarity for: {current_slide.get('header', 'Unknown')}")

        for processed_slide in self.processed_slides:
            similarity = self._calculate_similarity(current_slide, processed_slide)

            if similarity.similarity_score >= self.thresholds['concept_match']:
                matches.append(similarity)

        # Sort by similarity score (highest first)
        matches.sort(key=lambda x: x.similarity_score, reverse=True)

        if matches:
            print(f"   📋 Found {len(matches)} similar slides:")
            for match in matches[:3]:  # Show top 3
                print(f"      {match.slide2_id}: {match.similarity_score:.1%} ({match.match_type})")

        return matches

    def _calculate_similarity(self, current_slide: Dict, processed_slide: ProcessedSlide) -> SimilarityMatch:
        """Calculate similarity between two slides"""

        current_id = self._generate_slide_id(current_slide)
        processed_id = processed_slide.slide_id

        # Text similarity
        text_similarity = self._calculate_text_similarity(current_slide, processed_slide)

        # Concept similarity
        concept_similarity, shared_concepts = self._calculate_concept_similarity(current_slide, processed_slide)

        # Header similarity
        header_similarity = self._calculate_header_similarity(current_slide, processed_slide)

        # Weighted overall similarity
        overall_similarity = (
            text_similarity * 0.4 +
            concept_similarity * 0.4 +
            header_similarity * 0.2
        )

        # Determine match type
        match_type = self._determine_match_type(overall_similarity)

        # Calculate confidence
        confidence = self._calculate_confidence(text_similarity, concept_similarity, header_similarity)

        # Can we reuse the explanation?
        can_reuse = overall_similarity >= self.thresholds['similar']

        return SimilarityMatch(
            slide1_id=current_id,
            slide2_id=processed_id,
            similarity_score=overall_similarity,
            match_type=match_type,
            shared_concepts=shared_concepts,
            confidence=confidence,
            can_reuse_explanation=can_reuse
        )

    def _calculate_text_similarity(self, current_slide: Dict, processed_slide: ProcessedSlide) -> float:
        """Calculate text-based similarity using content and notes"""

        # Combine text from current slide
        current_text = f"{current_slide.get('slide_content', '')} {current_slide.get('facilitator_notes', '')}"

        # Combine text from processed slide
        processed_text = f"{processed_slide.content} {processed_slide.facilitator_notes}"

        # Clean and normalize text
        current_clean = self._clean_text(current_text)
        processed_clean = self._clean_text(processed_text)

        if not current_clean or not processed_clean:
            return 0.0

        # Use SequenceMatcher for text similarity
        similarity = SequenceMatcher(None, current_clean, processed_clean).ratio()

        return similarity

    def _calculate_concept_similarity(self, current_slide: Dict, processed_slide: ProcessedSlide) -> Tuple[float, List[str]]:
        """Calculate similarity based on shared HP concepts"""

        # Extract concepts from current slide (simple keyword matching for now)
        current_concepts = self._extract_concepts(current_slide.get('facilitator_notes', ''))

        # Get concepts from processed slide
        processed_concepts = processed_slide.key_concepts

        if not current_concepts and not processed_concepts:
            return 0.0, []

        # Find shared concepts
        shared = list(set(current_concepts) & set(processed_concepts))

        if not current_concepts or not processed_concepts:
            return 0.0, shared

        # Calculate Jaccard similarity
        union = list(set(current_concepts) | set(processed_concepts))
        similarity = len(shared) / len(union) if union else 0.0

        return similarity, shared

    def _calculate_header_similarity(self, current_slide: Dict, processed_slide: ProcessedSlide) -> float:
        """Calculate similarity based on slide headers"""

        current_header = self._clean_text(current_slide.get('header', ''))
        processed_header = self._clean_text(processed_slide.header)

        if not current_header or not processed_header:
            return 0.0

        return SequenceMatcher(None, current_header, processed_header).ratio()

    def _clean_text(self, text: str) -> str:
        """Clean and normalize text for comparison"""
        if not text:
            return ""

        # Convert to lowercase
        text = text.lower()

        # Remove slide markers and page references
        text = re.sub(r'slide\s+\d+', '', text)
        text = re.sub(r'page\s+\d+', '', text)

        # Remove punctuation and extra whitespace
        text = re.sub(r'[^\w\s]', ' ', text)
        text = re.sub(r'\s+', ' ', text)

        return text.strip()

    def _extract_concepts(self, text: str) -> List[str]:
        """Extract HP concepts from text (simple keyword matching)"""

        hp_keywords = [
            'error precursor', 'latent condition', 'active trigger', 'human performance',
            'organizational drift', 'resident pathogen', 'system-induced error',
            'swiss cheese model', 'hindsight bias', 'normalization', 'complacency',
            'task complexity', 'performance mode', 'cognitive load', 'situational awareness',
            'human error', 'safety culture', 'error trap', 'learning team'
        ]

        text_lower = text.lower()
        found_concepts = []

        for concept in hp_keywords:
            if concept in text_lower:
                found_concepts.append(concept)

        return found_concepts

    def _determine_match_type(self, similarity_score: float) -> str:
        """Determine the type of match based on similarity score"""

        if similarity_score >= self.thresholds['identical']:
            return "identical"
        elif similarity_score >= self.thresholds['similar']:
            return "similar"
        elif similarity_score >= self.thresholds['concept_match']:
            return "concept_match"
        else:
            return "no_match"

    def _calculate_confidence(self, text_sim: float, concept_sim: float, header_sim: float) -> float:
        """Calculate confidence in the similarity match"""

        # Higher confidence if multiple similarity types are high
        high_scores = sum(1 for score in [text_sim, concept_sim, header_sim] if score > 0.7)

        if high_scores >= 2:
            return 0.9
        elif high_scores >= 1:
            return 0.7
        else:
            return 0.5

    def _generate_slide_id(self, slide: Dict) -> str:
        """Generate a unique ID for a slide"""
        module = slide.get('module', 'unknown')
        slide_num = slide.get('slide_number', 0)
        return f"{module}_slide_{slide_num}"

    def get_reusable_explanation(self, similarity_match: SimilarityMatch) -> Optional[Dict]:
        """Get the explanation from a similar slide for reuse"""

        if not similarity_match.can_reuse_explanation:
            return None

        # Find the processed slide
        processed_slide = next(
            (slide for slide in self.processed_slides if slide.slide_id == similarity_match.slide2_id),
            None
        )

        if not processed_slide:
            return None

        return {
            'explanation': processed_slide.explanation,
            'examples': processed_slide.examples,
            'key_concepts': processed_slide.key_concepts,
            'source_slide': similarity_match.slide2_id,
            'similarity_score': similarity_match.similarity_score,
            'adaptation_needed': similarity_match.match_type == "concept_match"
        }

    def generate_similarity_report(self, matches: List[SimilarityMatch]) -> Dict:
        """Generate a report on similarity findings"""

        if not matches:
            return {
                'total_matches': 0,
                'can_reuse': 0,
                'highest_similarity': 0.0,
                'recommendations': ['No similar slides found - process as new content']
            }

        can_reuse_count = sum(1 for match in matches if match.can_reuse_explanation)
        highest_similarity = max(match.similarity_score for match in matches)

        recommendations = []

        if highest_similarity >= self.thresholds['identical']:
            recommendations.append("Identical slide found - reuse explanation directly")
        elif highest_similarity >= self.thresholds['similar']:
            recommendations.append("Similar slide found - reuse with minor adaptations")
        elif highest_similarity >= self.thresholds['concept_match']:
            recommendations.append("Concept similarity found - adapt existing explanation")

        if can_reuse_count > 1:
            recommendations.append(f"Multiple reusable explanations available ({can_reuse_count})")

        return {
            'total_matches': len(matches),
            'can_reuse': can_reuse_count,
            'highest_similarity': highest_similarity,
            'recommendations': recommendations,
            'top_matches': [
                {
                    'slide_id': match.slide2_id,
                    'similarity': match.similarity_score,
                    'match_type': match.match_type,
                    'shared_concepts': match.shared_concepts
                }
                for match in matches[:3]
            ]
        }

if __name__ == "__main__":
    # Test the Similarity Detection Skill
    similarity_detector = SimilarityDetectionSkill()

    # Test with sample slides
    test_slide1 = {
        'module': 'module1',
        'slide_number': 5,
        'header': 'Human Performance Error Precursors',
        'slide_content': 'Slide Title: Error Precursors',
        'facilitator_notes': 'Error precursors are warning signs that human error might occur. These include latent conditions and active triggers that combine to create incidents.'
    }

    test_slide2 = {
        'module': 'module2',
        'slide_number': 3,
        'header': 'Understanding Error Precursors',
        'slide_content': 'Slide Title: Error Precursors Overview',
        'facilitator_notes': 'Error precursors represent warning signs of potential human error. Understanding latent conditions helps prevent incidents.'
    }

    print("🧪 Testing Similarity Detection:")

    # Process first slide (simulate it being processed)
    processed_slide1 = ProcessedSlide(
        slide_id="module1_slide_5",
        module="module1",
        slide_number=5,
        header="Human Performance Error Precursors",
        content="Slide Title: Error Precursors",
        facilitator_notes="Error precursors are warning signs that human error might occur...",
        key_concepts=["error precursor", "latent condition", "active trigger"],
        explanation="Warning signs help us spot problems before they become accidents...",
        examples=["Like checking your car before a long trip"],
        processing_timestamp="2025-01-01T12:00:00"
    )

    # Save it to simulate previous processing
    similarity_detector.save_processed_slide(processed_slide1)

    # Now check similarity for second slide
    matches = similarity_detector.find_similar_slides(test_slide2)

    if matches:
        best_match = matches[0]
        print(f"\n📊 Best match: {best_match.slide2_id}")
        print(f"   Similarity: {best_match.similarity_score:.1%}")
        print(f"   Match type: {best_match.match_type}")
        print(f"   Can reuse: {best_match.can_reuse_explanation}")
        print(f"   Shared concepts: {best_match.shared_concepts}")

        # Get reusable explanation
        reusable = similarity_detector.get_reusable_explanation(best_match)
        if reusable:
            print(f"\n💡 Reusable explanation available:")
            print(f"   Source: {reusable['source_slide']}")
            print(f"   Adaptation needed: {reusable['adaptation_needed']}")

        # Generate report
        report = similarity_detector.generate_similarity_report(matches)
        print(f"\n📋 Similarity Report:")
        print(f"   Total matches: {report['total_matches']}")
        print(f"   Can reuse: {report['can_reuse']}")
        print(f"   Recommendations: {report['recommendations']}")
    else:
        print("\n❌ No similar slides found")