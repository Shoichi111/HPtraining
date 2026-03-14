#!/usr/bin/env python3
"""
Slide Classification Skill - Identifies slide types and processing priorities
"""

import re
from typing import Dict, List, Tuple
from dataclasses import dataclass
from enum import Enum

class SlideType(Enum):
    """Types of slides in HP facilitator guides"""
    CONTENT = "content"           # Instructional content slides
    WELCOME = "welcome"           # Welcome/introduction slides
    TRANSITION = "transition"     # Module transitions
    AGENDA = "agenda"             # Agenda or overview slides
    BREAK = "break"               # Break or pause slides
    ACTIVITY = "activity"         # Group activities
    SUMMARY = "summary"           # Summary or recap slides
    UNKNOWN = "unknown"           # Unable to classify

class ProcessingPriority(Enum):
    """Processing priority levels"""
    HIGH = 1      # Core instructional content
    MEDIUM = 2    # Supporting content
    LOW = 3       # Optional content
    SKIP = 4      # Skip processing

@dataclass
class SlideClassification:
    """Classification result for a slide"""
    slide_type: SlideType
    priority: ProcessingPriority
    confidence: float
    reasoning: str
    should_process: bool
    estimated_time: int  # minutes to explain

class SlideClassificationSkill:
    def __init__(self):
        # Keywords that indicate different slide types
        self.classification_patterns = {
            SlideType.WELCOME: {
                'keywords': ['welcome', 'introduction', 'getting started', 'hello', 'greetings'],
                'header_patterns': [r'welcome\s+to', r'introduction', r'getting\s+started'],
                'priority': ProcessingPriority.LOW
            },
            SlideType.AGENDA: {
                'keywords': ['agenda', 'overview', 'outline', 'objectives', 'learning objectives', 'today we will'],
                'header_patterns': [r'agenda', r'overview', r'objectives?', r'today.*will'],
                'priority': ProcessingPriority.MEDIUM
            },
            SlideType.TRANSITION: {
                'keywords': ['next module', 'moving on', 'transition', 'now we will', 'let\'s move'],
                'header_patterns': [r'module\s+\d+', r'next', r'moving\s+on'],
                'priority': ProcessingPriority.SKIP
            },
            SlideType.BREAK: {
                'keywords': ['break', 'pause', 'stretch', 'coffee', 'questions so far'],
                'header_patterns': [r'break', r'pause', r'questions?'],
                'priority': ProcessingPriority.SKIP
            },
            SlideType.ACTIVITY: {
                'keywords': ['activity', 'exercise', 'discussion', 'group work', 'think about', 'work with'],
                'header_patterns': [r'activity', r'exercise', r'discussion', r'group'],
                'priority': ProcessingPriority.MEDIUM
            },
            SlideType.SUMMARY: {
                'keywords': ['summary', 'recap', 'review', 'key points', 'remember', 'takeaway'],
                'header_patterns': [r'summary', r'recap', r'review', r'key\s+points'],
                'priority': ProcessingPriority.MEDIUM
            }
        }

        # HP-specific content indicators (high priority)
        self.hp_content_indicators = [
            'error precursor', 'latent condition', 'active trigger', 'human performance',
            'organizational drift', 'resident pathogen', 'system-induced error',
            'swiss cheese model', 'hindsight bias', 'normalization', 'complacency',
            'task complexity', 'performance mode', 'cognitive load', 'situational awareness'
        ]

    def classify_slide(self, slide_header: str, slide_content: str, facilitator_notes: str, slide_number: int) -> SlideClassification:
        """Classify a slide and determine processing priority"""

        # Combine all text for analysis
        all_text = f"{slide_header} {slide_content} {facilitator_notes}".lower()

        # Step 1: Check for HP content (highest priority)
        hp_content_score = self._check_hp_content(all_text)

        # Step 2: Apply classification patterns
        slide_type, pattern_confidence = self._apply_classification_patterns(slide_header, all_text)

        # Step 3: Determine priority and processing decision
        priority, should_process = self._determine_priority(slide_type, hp_content_score)

        # Step 4: Calculate overall confidence
        confidence = self._calculate_confidence(pattern_confidence, hp_content_score, slide_type)

        # Step 5: Generate reasoning
        reasoning = self._generate_reasoning(slide_type, hp_content_score, pattern_confidence)

        # Step 6: Estimate processing time
        estimated_time = self._estimate_processing_time(slide_type, len(facilitator_notes))

        return SlideClassification(
            slide_type=slide_type,
            priority=priority,
            confidence=confidence,
            reasoning=reasoning,
            should_process=should_process,
            estimated_time=estimated_time
        )

    def _check_hp_content(self, text: str) -> float:
        """Check how much HP-specific content is in the slide"""
        hp_matches = 0
        for indicator in self.hp_content_indicators:
            if indicator in text:
                hp_matches += 1

        # Return score from 0.0 to 1.0
        return min(hp_matches / 3.0, 1.0)  # Normalize against finding 3 indicators

    def _apply_classification_patterns(self, header: str, text: str) -> Tuple[SlideType, float]:
        """Apply classification patterns to determine slide type"""

        best_match = SlideType.UNKNOWN
        best_confidence = 0.0

        for slide_type, patterns in self.classification_patterns.items():
            confidence = 0.0

            # Check keywords
            keyword_matches = sum(1 for keyword in patterns['keywords'] if keyword in text)
            if keyword_matches > 0:
                confidence += keyword_matches / len(patterns['keywords'])

            # Check header patterns (weighted more heavily)
            for pattern in patterns['header_patterns']:
                if re.search(pattern, header, re.IGNORECASE):
                    confidence += 0.5

            # Normalize confidence
            confidence = min(confidence, 1.0)

            if confidence > best_confidence:
                best_confidence = confidence
                best_match = slide_type

        return best_match, best_confidence

    def _determine_priority(self, slide_type: SlideType, hp_content_score: float) -> Tuple[ProcessingPriority, bool]:
        """Determine processing priority and whether to process the slide"""

        # High HP content overrides slide type
        if hp_content_score >= 0.5:
            return ProcessingPriority.HIGH, True

        # Use slide type priority
        if slide_type in self.classification_patterns:
            base_priority = self.classification_patterns[slide_type]['priority']
        else:
            # Unknown slides get medium priority if they have some content
            base_priority = ProcessingPriority.MEDIUM

        # Determine if we should process
        should_process = base_priority in [ProcessingPriority.HIGH, ProcessingPriority.MEDIUM]

        return base_priority, should_process

    def _calculate_confidence(self, pattern_confidence: float, hp_content_score: float, slide_type: SlideType) -> float:
        """Calculate overall classification confidence"""

        # Start with pattern matching confidence
        confidence = pattern_confidence

        # Boost confidence if HP content is detected
        if hp_content_score > 0:
            confidence = max(confidence, hp_content_score * 0.8)

        # Known slide types get higher confidence
        if slide_type != SlideType.UNKNOWN:
            confidence = max(confidence, 0.6)

        return min(confidence, 1.0)

    def _generate_reasoning(self, slide_type: SlideType, hp_content_score: float, pattern_confidence: float) -> str:
        """Generate human-readable reasoning for the classification"""

        reasons = []

        if hp_content_score >= 0.5:
            reasons.append(f"Contains significant HP content (score: {hp_content_score:.1f})")

        if pattern_confidence >= 0.5:
            reasons.append(f"Matches {slide_type.value} patterns (confidence: {pattern_confidence:.1f})")

        if slide_type == SlideType.UNKNOWN:
            reasons.append("No clear pattern match - treating as content")

        if not reasons:
            reasons.append("Low confidence classification")

        return "; ".join(reasons)

    def _estimate_processing_time(self, slide_type: SlideType, content_length: int) -> int:
        """Estimate time needed to process this slide (in minutes)"""

        # Base time estimates by slide type
        base_times = {
            SlideType.CONTENT: 5,
            SlideType.ACTIVITY: 7,
            SlideType.SUMMARY: 3,
            SlideType.AGENDA: 2,
            SlideType.WELCOME: 1,
            SlideType.TRANSITION: 1,
            SlideType.BREAK: 1,
            SlideType.UNKNOWN: 4
        }

        base_time = base_times.get(slide_type, 4)

        # Adjust based on content length
        if content_length > 500:
            base_time += 2
        elif content_length > 1000:
            base_time += 4

        return base_time

    def classify_all_slides(self, slides_data: List[Dict]) -> List[SlideClassification]:
        """Classify a list of slides"""

        print(f"🔍 Classifying {len(slides_data)} slides...")

        classifications = []
        total_processing_time = 0

        for slide in slides_data:
            classification = self.classify_slide(
                slide.get('header', ''),
                slide.get('slide_content', ''),
                slide.get('facilitator_notes', ''),
                slide.get('slide_number', 0)
            )

            classifications.append(classification)

            if classification.should_process:
                total_processing_time += classification.estimated_time

        # Print summary
        content_slides = sum(1 for c in classifications if c.slide_type == SlideType.CONTENT)
        high_priority = sum(1 for c in classifications if c.priority == ProcessingPriority.HIGH)
        to_process = sum(1 for c in classifications if c.should_process)

        print(f"📊 Classification Summary:")
        print(f"   Content slides: {content_slides}")
        print(f"   High priority: {high_priority}")
        print(f"   Will process: {to_process}/{len(slides_data)}")
        print(f"   Estimated time: {total_processing_time} minutes")

        return classifications

    def get_processing_order(self, classifications: List[SlideClassification], slides_data: List[Dict]) -> List[Tuple[Dict, SlideClassification]]:
        """Get slides in optimal processing order"""

        # Combine slides with their classifications
        slide_pairs = list(zip(slides_data, classifications))

        # Filter to only slides that should be processed
        to_process = [(slide, classification) for slide, classification in slide_pairs if classification.should_process]

        # Sort by priority (HIGH first), then by slide number
        to_process.sort(key=lambda x: (x[1].priority.value, x[0].get('slide_number', 999)))

        print(f"📋 Processing order: {len(to_process)} slides")

        return to_process

if __name__ == "__main__":
    # Test the Slide Classification Skill
    classifier = SlideClassificationSkill()

    # Test samples
    test_slides = [
        {
            'header': 'Welcome to Human Performance Training',
            'slide_content': 'Slide Title: Welcome',
            'facilitator_notes': 'Welcome everyone to today\'s training session.',
            'slide_number': 1
        },
        {
            'header': 'Error Precursors Overview',
            'slide_content': 'Slide Title: Error Precursors',
            'facilitator_notes': 'Error precursors are warning signs that human error might occur. Understanding latent conditions and active triggers is fundamental to preventing incidents.',
            'slide_number': 2
        },
        {
            'header': 'Break Time',
            'slide_content': 'Slide Title: Take a Break',
            'facilitator_notes': 'Let\'s take a 15 minute break. Please be back at...',
            'slide_number': 3
        }
    ]

    print("🧪 Testing Slide Classification:")
    classifications = classifier.classify_all_slides(test_slides)

    for i, (slide, classification) in enumerate(zip(test_slides, classifications)):
        print(f"\nSlide {slide['slide_number']}: {slide['header']}")
        print(f"   Type: {classification.slide_type.value}")
        print(f"   Priority: {classification.priority.name}")
        print(f"   Process: {classification.should_process}")
        print(f"   Confidence: {classification.confidence:.1%}")
        print(f"   Reasoning: {classification.reasoning}")
        print(f"   Est. time: {classification.estimated_time} min")

    print(f"\n📋 Processing order:")
    processing_order = classifier.get_processing_order(classifications, test_slides)
    for slide, classification in processing_order:
        print(f"   Slide {slide['slide_number']}: {slide['header']} ({classification.priority.name})")