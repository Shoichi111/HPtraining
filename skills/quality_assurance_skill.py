#!/usr/bin/env python3
"""
Quality Assurance Skill - Final content validation for grade level, accuracy, and completeness
"""

import re
import json
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

class QualityLevel(Enum):
    """Quality assessment levels"""
    EXCELLENT = "excellent"    # Ready for immediate use
    GOOD = "good"             # Minor improvements needed
    ACCEPTABLE = "acceptable"  # Some issues but usable
    NEEDS_WORK = "needs_work" # Significant issues
    UNACCEPTABLE = "unacceptable"  # Major problems

@dataclass
class QualityIssue:
    """Represents a quality issue found in content"""
    category: str  # "readability", "accuracy", "completeness", "formatting"
    severity: str  # "critical", "high", "medium", "low"
    description: str
    suggestion: str
    location: str  # Where in the content this issue occurs

@dataclass
class QualityAssessment:
    """Complete quality assessment of processed slide content"""
    overall_quality: QualityLevel
    grade_level: int
    readability_score: float
    completeness_score: float
    accuracy_confidence: float
    issues: List[QualityIssue]
    recommendations: List[str]
    ready_for_use: bool

class QualityAssuranceSkill:
    def __init__(self):
        # Reading level indicators
        self.complex_words = [
            "facilitate", "demonstrate", "implement", "comprehensive", "methodology",
            "fundamental", "significant", "appropriate", "subsequently", "utilize",
            "commence", "terminate", "adequate", "participate", "contribute",
            "organizational", "environmental", "characteristics", "deviation",
            "unfavourable", "simultaneously", "proficiency", "deficiencies"
        ]

        # Grade 8 target words (should be used instead)
        self.simple_alternatives = {
            "facilitate": "help",
            "demonstrate": "show",
            "implement": "put into action",
            "comprehensive": "complete",
            "methodology": "method",
            "fundamental": "basic",
            "significant": "important",
            "appropriate": "right",
            "subsequently": "then",
            "utilize": "use"
        }

        # Content completeness indicators
        self.required_elements = {
            "explanation": "clear explanation of the concept",
            "examples": "real-life examples or analogies",
            "key_concepts": "identification of key HP concepts",
            "instructor_tips": "guidance for instructors"
        }

    def assess_content_quality(self, processed_content: Dict, original_slide: Dict = None) -> QualityAssessment:
        """Perform comprehensive quality assessment of processed slide content"""

        print(f"🔍 Assessing quality of processed content...")

        # Extract text for analysis
        explanation = processed_content.get("explanation", "")
        examples = processed_content.get("examples", [])
        key_concepts = processed_content.get("key_concepts", [])
        instructor_tips = processed_content.get("instructor_tips", [])

        # Combine all text for overall assessment
        all_text = f"{explanation} {' '.join(examples)} {' '.join(instructor_tips)}"

        # Perform individual assessments
        grade_level = self._assess_grade_level(all_text)
        readability_score = self._assess_readability(all_text)
        completeness_score = self._assess_completeness(processed_content)
        accuracy_confidence = processed_content.get("validation_confidence", 0.7)

        # Identify quality issues
        issues = []
        issues.extend(self._check_readability_issues(all_text))
        issues.extend(self._check_completeness_issues(processed_content))
        issues.extend(self._check_accuracy_issues(processed_content))
        issues.extend(self._check_formatting_issues(processed_content))

        # Determine overall quality
        overall_quality = self._determine_overall_quality(grade_level, completeness_score, accuracy_confidence, issues)

        # Generate recommendations
        recommendations = self._generate_recommendations(issues, grade_level, completeness_score)

        # Determine if ready for use
        ready_for_use = overall_quality in [QualityLevel.EXCELLENT, QualityLevel.GOOD]

        assessment = QualityAssessment(
            overall_quality=overall_quality,
            grade_level=grade_level,
            readability_score=readability_score,
            completeness_score=completeness_score,
            accuracy_confidence=accuracy_confidence,
            issues=issues,
            recommendations=recommendations,
            ready_for_use=ready_for_use
        )

        print(f"✅ Quality assessment complete: {overall_quality.value} ({grade_level}th grade level)")

        return assessment

    def _assess_grade_level(self, text: str) -> int:
        """Assess reading grade level using multiple metrics"""
        if not text.strip():
            return 12  # Default high if no text

        # Simple metrics for grade level estimation
        sentences = self._count_sentences(text)
        words = len(text.split())
        syllables = self._count_syllables(text)

        if sentences == 0:
            return 12

        # Simple Flesch-Kincaid approximation
        avg_sentence_length = words / sentences
        avg_syllables = syllables / words if words > 0 else 3

        # Simplified grade level calculation
        grade_level = (0.39 * avg_sentence_length) + (11.8 * avg_syllables) - 15.59

        # Adjust for complex vocabulary
        complex_word_ratio = self._count_complex_words(text) / words if words > 0 else 0
        if complex_word_ratio > 0.15:  # More than 15% complex words
            grade_level += 2

        return max(6, min(16, round(grade_level)))  # Clamp between 6-16

    def _assess_readability(self, text: str) -> float:
        """Assess readability on a scale of 0.0 to 1.0"""
        if not text.strip():
            return 0.0

        readability = 1.0

        # Check average sentence length (target: 10-15 words)
        sentences = self._count_sentences(text)
        words = len(text.split())
        if sentences > 0:
            avg_length = words / sentences
            if avg_length > 20:
                readability -= 0.2
            elif avg_length > 25:
                readability -= 0.4

        # Check complex word usage
        complex_ratio = self._count_complex_words(text) / words if words > 0 else 0
        if complex_ratio > 0.1:
            readability -= complex_ratio

        # Check for passive voice (simplified)
        passive_indicators = len(re.findall(r'\b(was|were|been|being)\s+\w+ed\b', text, re.IGNORECASE))
        if passive_indicators > sentences * 0.3:  # More than 30% passive
            readability -= 0.1

        return max(0.0, readability)

    def _assess_completeness(self, content: Dict) -> float:
        """Assess completeness of content elements"""
        score = 0.0
        total_elements = len(self.required_elements)

        for element, description in self.required_elements.items():
            element_content = content.get(element, "")

            if element == "examples":
                element_content = content.get("examples", [])
                if isinstance(element_content, list) and element_content:
                    score += 1.0
            elif element == "key_concepts":
                element_content = content.get("key_concepts", [])
                if isinstance(element_content, list) and element_content:
                    score += 1.0
            elif element == "instructor_tips":
                element_content = content.get("instructor_tips", [])
                if isinstance(element_content, list) and element_content:
                    score += 1.0
            else:
                if element_content and len(str(element_content).strip()) > 50:  # Meaningful content
                    score += 1.0

        return score / total_elements

    def _check_readability_issues(self, text: str) -> List[QualityIssue]:
        """Check for readability issues"""
        issues = []

        # Check for overly complex words
        words = text.split()
        complex_words_found = [word for word in words if word.lower().strip('.,!?') in self.complex_words]

        if len(complex_words_found) > len(words) * 0.1:  # More than 10% complex words
            issues.append(QualityIssue(
                category="readability",
                severity="medium",
                description=f"Contains {len(complex_words_found)} complex words that may be difficult for grade 8 level",
                suggestion="Replace complex words with simpler alternatives",
                location="throughout text"
            ))

        # Check sentence length
        sentences = text.split('.')
        long_sentences = [s for s in sentences if len(s.split()) > 25]

        if long_sentences:
            issues.append(QualityIssue(
                category="readability",
                severity="medium",
                description=f"Contains {len(long_sentences)} sentences with more than 25 words",
                suggestion="Break long sentences into shorter ones",
                location="various sentences"
            ))

        # Check for jargon that wasn't simplified
        hp_jargon = ["latent conditions", "error precursors", "organizational drift"]
        jargon_found = [term for term in hp_jargon if term in text.lower()]

        if jargon_found:
            issues.append(QualityIssue(
                category="readability",
                severity="low",
                description=f"Contains HP jargon: {', '.join(jargon_found)}",
                suggestion="Ensure jargon terms are explained in simple language",
                location="concept definitions"
            ))

        return issues

    def _check_completeness_issues(self, content: Dict) -> List[QualityIssue]:
        """Check for completeness issues"""
        issues = []

        # Check required elements
        for element, description in self.required_elements.items():
            element_content = content.get(element)

            if not element_content:
                issues.append(QualityIssue(
                    category="completeness",
                    severity="high",
                    description=f"Missing {description}",
                    suggestion=f"Add {element} to complete the slide explanation",
                    location=element
                ))
            elif isinstance(element_content, str) and len(element_content.strip()) < 50:
                issues.append(QualityIssue(
                    category="completeness",
                    severity="medium",
                    description=f"{description} is too brief",
                    suggestion=f"Expand the {element} with more detail",
                    location=element
                ))

        # Check for real-world examples
        examples = content.get("examples", [])
        if examples:
            real_world_indicators = ["construction", "job site", "driving", "home", "family"]
            has_real_world = any(any(indicator in str(example).lower() for indicator in real_world_indicators) for example in examples)

            if not has_real_world:
                issues.append(QualityIssue(
                    category="completeness",
                    severity="medium",
                    description="Examples don't appear to use real-world contexts",
                    suggestion="Add examples from construction, driving, or daily life",
                    location="examples"
                ))

        return issues

    def _check_accuracy_issues(self, content: Dict) -> List[QualityIssue]:
        """Check for potential accuracy issues"""
        issues = []

        # Check validation confidence
        validation_confidence = content.get("validation_confidence", 0.0)

        if validation_confidence < 0.7:
            issues.append(QualityIssue(
                category="accuracy",
                severity="high",
                description=f"Low validation confidence ({validation_confidence:.1%})",
                suggestion="Review content against HP source materials",
                location="overall content"
            ))

        # Check for common accuracy red flags
        explanation = content.get("explanation", "").lower()

        accuracy_red_flags = {
            "100% prevent": "Claims of 100% prevention are unrealistic",
            "eliminate all errors": "Human error cannot be completely eliminated",
            "blame the worker": "HP focuses on systems, not individual blame"
        }

        for flag, issue_description in accuracy_red_flags.items():
            if flag in explanation:
                issues.append(QualityIssue(
                    category="accuracy",
                    severity="critical",
                    description=issue_description,
                    suggestion=f"Revise content to align with HP principles",
                    location="explanation"
                ))

        return issues

    def _check_formatting_issues(self, content: Dict) -> List[QualityIssue]:
        """Check for formatting and structure issues"""
        issues = []

        # Check if explanation is well-structured
        explanation = content.get("explanation", "")
        if explanation and len(explanation) > 500 and '.' not in explanation:
            issues.append(QualityIssue(
                category="formatting",
                severity="medium",
                description="Long explanation appears to be a single sentence",
                suggestion="Break into multiple sentences with proper punctuation",
                location="explanation"
            ))

        # Check examples format
        examples = content.get("examples", [])
        if examples and not isinstance(examples, list):
            issues.append(QualityIssue(
                category="formatting",
                severity="low",
                description="Examples are not properly formatted as a list",
                suggestion="Structure examples as a list for better readability",
                location="examples"
            ))

        return issues

    def _determine_overall_quality(self, grade_level: int, completeness: float, accuracy: float, issues: List[QualityIssue]) -> QualityLevel:
        """Determine overall quality level"""

        # Critical issues make content unacceptable
        critical_issues = [i for i in issues if i.severity == "critical"]
        if critical_issues:
            return QualityLevel.UNACCEPTABLE

        # High issues need work
        high_issues = [i for i in issues if i.severity == "high"]
        if len(high_issues) >= 3:
            return QualityLevel.NEEDS_WORK

        # Check grade level (target is 8 or below)
        if grade_level > 10:
            return QualityLevel.NEEDS_WORK

        # Check completeness
        if completeness < 0.5:
            return QualityLevel.NEEDS_WORK

        # Check accuracy
        if accuracy < 0.7:
            return QualityLevel.NEEDS_WORK

        # Quality levels based on overall metrics
        if grade_level <= 8 and completeness >= 0.8 and accuracy >= 0.9 and len(high_issues) == 0:
            return QualityLevel.EXCELLENT
        elif grade_level <= 9 and completeness >= 0.7 and accuracy >= 0.8:
            return QualityLevel.GOOD
        else:
            return QualityLevel.ACCEPTABLE

    def _generate_recommendations(self, issues: List[QualityIssue], grade_level: int, completeness: float) -> List[str]:
        """Generate actionable recommendations"""
        recommendations = []

        # Critical issues first
        critical_issues = [i for i in issues if i.severity == "critical"]
        for issue in critical_issues:
            recommendations.append(f"CRITICAL: {issue.suggestion}")

        # High priority issues
        high_issues = [i for i in issues if i.severity == "high"]
        for issue in high_issues[:3]:  # Limit to top 3
            recommendations.append(f"HIGH: {issue.suggestion}")

        # Grade level recommendations
        if grade_level > 8:
            recommendations.append(f"Simplify language to reduce from grade {grade_level} to grade 8 level")

        # Completeness recommendations
        if completeness < 0.8:
            recommendations.append("Add missing content elements to improve completeness")

        # General recommendations if no major issues
        if not recommendations:
            recommendations.append("Content meets quality standards - ready for use")

        return recommendations

    def _count_sentences(self, text: str) -> int:
        """Count sentences in text"""
        sentences = re.split(r'[.!?]+', text)
        return len([s for s in sentences if s.strip()])

    def _count_syllables(self, text: str) -> int:
        """Rough syllable count"""
        words = text.split()
        total = 0
        for word in words:
            # Simple syllable counting (not perfect but adequate)
            word = word.lower().strip('.,!?')
            if word:
                vowels = 'aeiouy'
                syllables = 0
                prev_was_vowel = False
                for char in word:
                    if char in vowels:
                        if not prev_was_vowel:
                            syllables += 1
                        prev_was_vowel = True
                    else:
                        prev_was_vowel = False
                if word.endswith('e'):
                    syllables -= 1
                if syllables == 0:
                    syllables = 1
                total += syllables
        return total

    def _count_complex_words(self, text: str) -> int:
        """Count words that are considered complex for grade 8 level"""
        words = text.split()
        complex_count = 0
        for word in words:
            clean_word = word.lower().strip('.,!?')
            if clean_word in self.complex_words or len(clean_word) > 12:
                complex_count += 1
        return complex_count

if __name__ == "__main__":
    # Test the Quality Assurance Skill
    qa_skill = QualityAssuranceSkill()

    # Test with sample processed content
    test_content = {
        "explanation": "Warning signs help us spot problems before they become accidents. These are things like being in a hurry, using new equipment, or getting distracted. When we see these warning signs, we can take steps to prevent mistakes.",
        "examples": [
            "Like checking your car before a long trip",
            "Looking for wet spots before walking across a floor"
        ],
        "key_concepts": ["error precursors", "warning signs", "prevention"],
        "instructor_tips": [
            "Ask workers to share examples from their experience",
            "Focus on construction site examples"
        ],
        "validation_confidence": 0.85
    }

    print("🧪 Testing Quality Assurance Skill:")
    assessment = qa_skill.assess_content_quality(test_content)

    print(f"\n📊 Quality Assessment Results:")
    print(f"   Overall Quality: {assessment.overall_quality.value}")
    print(f"   Grade Level: {assessment.grade_level}")
    print(f"   Readability Score: {assessment.readability_score:.1%}")
    print(f"   Completeness Score: {assessment.completeness_score:.1%}")
    print(f"   Accuracy Confidence: {assessment.accuracy_confidence:.1%}")
    print(f"   Ready for Use: {assessment.ready_for_use}")

    if assessment.issues:
        print(f"\n⚠️  Quality Issues ({len(assessment.issues)}):")
        for issue in assessment.issues:
            print(f"   {issue.severity.upper()}: {issue.description}")

    print(f"\n💡 Recommendations:")
    for rec in assessment.recommendations:
        print(f"   - {rec}")

    # Test with poor quality content
    print(f"\n🧪 Testing with poor quality content:")
    poor_content = {
        "explanation": "This is a very brief explanation.",
        "examples": [],
        "key_concepts": [],
        "instructor_tips": [],
        "validation_confidence": 0.3
    }

    poor_assessment = qa_skill.assess_content_quality(poor_content)
    print(f"   Quality: {poor_assessment.overall_quality.value}")
    print(f"   Ready for Use: {poor_assessment.ready_for_use}")