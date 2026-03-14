#!/usr/bin/env python3
"""
Teaching Translation Skill - Converts HP jargon to grade 8 language with real-life examples
"""

import json
import re
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass

@dataclass
class TranslatedContent:
    """Data structure for translated slide content"""
    original_text: str
    simplified_text: str
    grade_level: int
    examples: List[str]
    key_concepts: List[str]
    instructor_tips: List[str]
    confidence_score: float

class TeachingTranslationSkill:
    def __init__(self, knowledge_base_path: str = "data/hp_knowledge_base.json"):
        self.knowledge_base_path = Path(knowledge_base_path)
        self.hp_knowledge = self._load_hp_knowledge()

        # Grade 8 vocabulary substitutions
        self.vocabulary_simplifications = {
            # HP-specific terms
            "human performance": "how people work and make mistakes",
            "error precursors": "warning signs that mistakes might happen",
            "latent conditions": "hidden problems waiting to cause trouble",
            "active trigger": "the final thing that causes an accident",
            "organizational drift": "when safety rules slowly get ignored over time",
            "resident pathogens": "hidden weaknesses in the system",
            "system-induced error": "mistakes caused by poor design",
            "swiss cheese model": "thinking of safety like slices of cheese with holes",
            "hindsight bias": "thinking past events were obvious after they happened",
            "normalization of deviance": "getting used to doing things the wrong way",
            "complacency": "getting too comfortable and not paying attention",
            "task complexity": "how hard or complicated a job is",
            "performance mode": "how focused someone is on their work",
            "cognitive load": "how much your brain has to think about",
            "situational awareness": "knowing what's happening around you",

            # General complex terms
            "facilitate": "help",
            "demonstrate": "show",
            "implement": "put into action",
            "mitigate": "reduce or prevent",
            "subsequent": "next",
            "prior": "before",
            "utilize": "use",
            "commence": "start",
            "terminate": "end",
            "comprehensive": "complete",
            "methodology": "method",
            "fundamental": "basic",
            "significant": "important",
            "appropriate": "right",
            "identify": "find",
            "establish": "set up",
            "maintain": "keep",
            "ensure": "make sure",
            "adequate": "enough",
            "participate": "take part",
            "contribute": "help",
            "evaluate": "check"
        }

        # Real-life example templates
        self.example_templates = {
            "driving": [
                "Like when driving a car...",
                "Think about when you're on the highway...",
                "Just like checking your blind spots..."
            ],
            "family": [
                "It's like when your kids...",
                "Similar to planning a family vacation...",
                "Just like teaching your teenager..."
            ],
            "home": [
                "Like fixing something around the house...",
                "Think about cooking dinner for the family...",
                "Just like doing yard work..."
            ],
            "work": [
                "Like on a construction site...",
                "Think about using power tools...",
                "Just like checking equipment before starting..."
            ]
        }

    def _load_hp_knowledge(self) -> Dict:
        """Load the HP knowledge base"""
        try:
            with open(self.knowledge_base_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"⚠️  Warning: Could not load HP knowledge base: {e}")
            return {"concepts": {}, "definitions": {}}

    def translate_slide_content(self, slide_content: str, facilitator_notes: str, slide_header: str) -> TranslatedContent:
        """Main translation function - explains concepts for instructor understanding"""

        print(f"🔄 Explaining slide concepts for instructor: {slide_header}")

        # Combine slide content and facilitator notes for analysis
        full_text = f"{slide_content}\n\n{facilitator_notes}"

        # Step 1: Identify HP concepts in the content
        key_concepts = self._identify_hp_concepts(full_text)

        # Step 2: Explain concepts for instructor understanding
        simplified_text = self._explain_for_instructor(facilitator_notes)

        # Step 3: Generate real-life examples
        examples = self._generate_examples(key_concepts, simplified_text)

        # Step 4: Create instructor tips
        instructor_tips = self._generate_instructor_tips(key_concepts, slide_header)

        # Step 5: Estimate grade level
        grade_level = self._estimate_grade_level(simplified_text)

        # Step 6: Calculate confidence score
        confidence_score = self._calculate_confidence(simplified_text, key_concepts)

        return TranslatedContent(
            original_text=facilitator_notes,
            simplified_text=simplified_text,
            grade_level=grade_level,
            examples=examples,
            key_concepts=key_concepts,
            instructor_tips=instructor_tips,
            confidence_score=confidence_score
        )

    def _identify_hp_concepts(self, text: str) -> List[str]:
        """Identify HP concepts mentioned in the text"""
        found_concepts = []
        text_lower = text.lower()

        # Check against our knowledge base
        for concept in self.hp_knowledge.get("concepts", {}):
            if concept.lower() in text_lower:
                found_concepts.append(concept)

        # Check against our vocabulary list
        for term in self.vocabulary_simplifications:
            if term.lower() in text_lower:
                if term not in found_concepts:
                    found_concepts.append(term)

        return found_concepts

    def _explain_for_instructor(self, text: str) -> str:
        """Explain concepts for instructor understanding"""
        explained = text

        # Apply vocabulary explanations in order of length (longest first to avoid partial matches)
        sorted_terms = sorted(self.vocabulary_simplifications.items(), key=lambda x: len(x[0]), reverse=True)

        for complex_term, explanation in sorted_terms:
            # Use word boundaries to avoid partial replacements
            pattern = r'\b' + re.escape(complex_term) + r'\b'
            explained = re.sub(pattern, explanation, explained, flags=re.IGNORECASE)

        # Clean up any awkward phrasing
        explained = self._clean_substitutions(explained)

        # Structure for instructor understanding
        explained = self._structure_for_instructor(explained)

        return explained

    def _simplify_vocabulary(self, text: str) -> str:
        """Replace complex vocabulary with simpler alternatives"""
        simplified = text

        # Apply vocabulary substitutions in order of length (longest first to avoid partial matches)
        sorted_terms = sorted(self.vocabulary_simplifications.items(), key=lambda x: len(x[0]), reverse=True)

        for complex_term, simple_term in sorted_terms:
            # Use word boundaries to avoid partial replacements
            pattern = r'\b' + re.escape(complex_term) + r'\b'
            simplified = re.sub(pattern, simple_term, simplified, flags=re.IGNORECASE)

        # Clean up any double substitutions or awkward phrasing
        simplified = self._clean_substitutions(simplified)

        # Simplify sentence structure
        simplified = self._simplify_sentences(simplified)

        return simplified

    def _structure_for_instructor(self, text: str) -> str:
        """Structure text for instructor understanding"""

        # Break down complex sentences for instructor comprehension
        sentences = text.split('.')
        structured_sentences = []

        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue

            # Add instructor context to complex concepts
            if len(sentence.split()) > 20:
                # Break long explanations into digestible parts
                for conjunction in [', and', ', but', ', however', ', therefore']:
                    if conjunction in sentence:
                        parts = sentence.split(conjunction)
                        structured_sentences.extend([part.strip() for part in parts if part.strip()])
                        break
                else:
                    structured_sentences.append(sentence)
            else:
                structured_sentences.append(sentence)

        # Rejoin with proper formatting
        result = '. '.join(structured_sentences)
        result = re.sub(r'\s+', ' ', result)  # Clean spacing

        return result.strip()

    def _clean_substitutions(self, text: str) -> str:
        """Clean up awkward phrasing from vocabulary substitutions"""
        # Fix common issues from substitutions
        text = re.sub(r'\bthe the final thing that causes an accident\b', 'the trigger event', text)
        text = re.sub(r'\bhidden problems waiting to cause trouble within\b', 'hidden problems in', text)
        text = re.sub(r'\ba the final thing\b', 'a trigger event', text)
        text = re.sub(r'\ban the final thing\b', 'a trigger event', text)

        # Fix spacing issues
        text = re.sub(r'\s+', ' ', text)

        return text.strip()

    def _simplify_sentences(self, text: str) -> str:
        """Break down complex sentences and use simpler structures"""

        # Split very long sentences
        sentences = text.split('.')
        simplified_sentences = []

        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue

            # Break long sentences (over 25 words)
            words = sentence.split()
            if len(words) > 25:
                # Try to split at conjunctions
                for conjunction in [', and', ', but', ', however', ', therefore']:
                    if conjunction in sentence:
                        parts = sentence.split(conjunction)
                        simplified_sentences.extend([part.strip() for part in parts if part.strip()])
                        break
                else:
                    # No natural break found, keep as is
                    simplified_sentences.append(sentence)
            else:
                simplified_sentences.append(sentence)

        # Rejoin sentences
        result = '. '.join(simplified_sentences)

        # Clean up formatting
        result = re.sub(r'\s+', ' ', result)  # Multiple spaces to single
        result = re.sub(r'\.+', '.', result)  # Multiple periods to single

        return result.strip()

    def _generate_examples(self, concepts: List[str], simplified_text: str) -> List[str]:
        """Generate real-life examples based on identified concepts"""
        examples = []

        # Map concepts to example categories
        concept_examples = {
            "error precursors": {
                "driving": "Like noticing your car pulling to one side before a tire goes flat",
                "home": "Like hearing a strange noise from your furnace before it breaks down",
                "work": "Like seeing cracks in concrete before it fails"
            },
            "latent conditions": {
                "driving": "Like driving on old tires that look fine but could blow out anytime",
                "home": "Like having old wiring that works fine until it overloads",
                "work": "Like using tools that haven't been maintained properly"
            },
            "active trigger": {
                "driving": "Like hitting a pothole that finally makes your worn tire blow out",
                "family": "Like the one argument that finally ends a relationship",
                "work": "Like the final stress that makes a weakened beam collapse"
            },
            "organizational drift": {
                "family": "Like how family rules slowly get ignored until no one follows them",
                "work": "Like safety meetings getting shorter and shorter until they're skipped",
                "home": "Like letting small repairs pile up until they become big problems"
            },
            "complacency": {
                "driving": "Like not checking your mirrors because you've never had a problem before",
                "work": "Like not wearing safety gear because 'nothing ever happens'",
                "home": "Like not testing smoke detectors because they've always worked"
            }
        }

        # Generate examples for each identified concept
        for concept in concepts[:3]:  # Limit to 3 examples to avoid overwhelming
            if concept in concept_examples:
                # Pick one example category randomly or based on context
                example_category = list(concept_examples[concept].keys())[0]
                example = concept_examples[concept][example_category]
                examples.append(example)

        # If no specific examples found, generate generic ones
        if not examples and concepts:
            examples.append("Think about everyday situations where small problems can lead to bigger ones.")

        return examples

    def _generate_instructor_tips(self, concepts: List[str], slide_header: str) -> List[str]:
        """Generate teaching tips for instructors"""
        tips = []

        # General teaching tips based on content
        if concepts:
            tips.append(f"Key concepts to emphasize: {', '.join(concepts[:3])}")

        # Specific tips based on slide content
        if "error" in slide_header.lower():
            tips.append("Ask workers to share examples from their own experience")
            tips.append("Use the construction site examples they know")

        if "safety" in slide_header.lower():
            tips.append("Connect to their daily safety practices")
            tips.append("Let them discuss what they've seen on job sites")

        if not tips:
            tips.append("Encourage questions and discussion")
            tips.append("Use examples from their work experience")

        return tips

    def _estimate_grade_level(self, text: str) -> int:
        """Rough estimate of reading grade level using basic metrics"""

        if not text.strip():
            return 12  # Default high if no text

        sentences = len([s for s in text.split('.') if s.strip()])
        words = len(text.split())

        if sentences == 0:
            return 12

        # Simple approximation based on average sentence length
        avg_sentence_length = words / sentences

        if avg_sentence_length <= 10:
            return 6
        elif avg_sentence_length <= 15:
            return 8
        elif avg_sentence_length <= 20:
            return 10
        else:
            return 12

    def _calculate_confidence(self, simplified_text: str, concepts: List[str]) -> float:
        """Calculate confidence score for the translation"""

        score = 0.5  # Base score

        # Higher confidence if we found HP concepts
        if concepts:
            score += 0.2

        # Higher confidence if text is reasonably long
        if len(simplified_text) > 100:
            score += 0.1

        # Higher confidence if grade level is appropriate
        grade_level = self._estimate_grade_level(simplified_text)
        if 6 <= grade_level <= 8:
            score += 0.2

        return min(score, 1.0)

    def format_for_instructor(self, translation: TranslatedContent, slide_number: int, slide_header: str) -> str:
        """Format the translated content for instructor use"""

        output = []
        output.append(f"## Slide {slide_number}: {slide_header}")
        output.append("")

        # Main explanation for instructor understanding
        output.append("### What This Slide Teaches You")
        output.append(translation.simplified_text)
        output.append("")

        # Key concepts
        if translation.key_concepts:
            output.append("### Key HP Concepts")
            for concept in translation.key_concepts:
                # Get definition if available
                definition = self.hp_knowledge.get("definitions", {}).get(concept, "")
                if definition:
                    output.append(f"- **{concept}**: {definition}")
                else:
                    output.append(f"- **{concept}**")
            output.append("")

        # Examples to help instructor understand
        if translation.examples:
            output.append("### Examples to Help You Understand")
            for example in translation.examples:
                output.append(f"- {example}")
            output.append("")

        # Tips for your understanding and teaching
        if translation.instructor_tips:
            output.append("### Tips for Your Understanding")
            for tip in translation.instructor_tips:
                output.append(f"- {tip}")
            output.append("")

        # Quality info
        output.append("### Content Quality")
        output.append(f"- Reading level: Grade {translation.grade_level}")
        output.append(f"- Translation confidence: {translation.confidence_score:.1%}")
        output.append("")

        output.append("---")
        output.append("")

        return '\n'.join(output)

if __name__ == "__main__":
    # Test the Teaching Translation Skill
    translator = TeachingTranslationSkill()

    # Test with sample content
    sample_content = "Slide Title: Human Performance Error Precursors"
    sample_notes = """
    Error precursors are conditions or events that increase the likelihood of human error.
    These precursors represent latent conditions within the organization that, when combined
    with an active trigger, can result in an unwanted event. Understanding and identifying
    these precursors is fundamental to preventing incidents.
    """

    translation = translator.translate_slide_content(sample_content, sample_notes, "Error Precursors")
    formatted = translator.format_for_instructor(translation, 1, "Error Precursors")

    print("🧪 Sample Translation:")
    print(formatted)