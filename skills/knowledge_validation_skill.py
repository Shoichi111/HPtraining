#!/usr/bin/env python3
"""
Knowledge Validation Skill - Validates explanations against HP knowledge base for accuracy
"""

import json
import re
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from enum import Enum

class ValidationStatus(Enum):
    """Validation status levels"""
    VALIDATED = "validated"           # Explanation matches HP knowledge
    PARTIAL = "partial"              # Some concepts validated, others need review
    INCONSISTENT = "inconsistent"    # Conflicts with HP knowledge
    INSUFFICIENT = "insufficient"    # Not enough HP knowledge to validate
    ERROR = "error"                  # Clear factual errors

class ValidationSeverity(Enum):
    """Severity of validation issues"""
    CRITICAL = "critical"    # Major factual errors
    HIGH = "high"           # Important concept misrepresentation
    MEDIUM = "medium"       # Minor inaccuracies
    LOW = "low"            # Style or preference issues

@dataclass
class ValidationIssue:
    """Represents a validation issue found in content"""
    issue_type: str
    severity: ValidationSeverity
    description: str
    suggested_fix: str
    source_reference: Optional[str]
    confidence: float

@dataclass
class ValidationResult:
    """Result of knowledge validation"""
    status: ValidationStatus
    overall_confidence: float
    concept_coverage: float  # % of concepts that are validated
    issues: List[ValidationIssue]
    validated_concepts: List[str]
    missing_concepts: List[str]
    suggestions: List[str]

class KnowledgeValidationSkill:
    def __init__(self, knowledge_base_path: str = "data/hp_knowledge_base.json"):
        self.knowledge_base_path = Path(knowledge_base_path)
        self.hp_knowledge = self._load_hp_knowledge()

        # Common misconceptions and their corrections
        self.common_misconceptions = {
            "human error is always the cause": "Human error is often a symptom of deeper system issues",
            "blame the worker": "Focus on system factors that contributed to the error",
            "accidents are random": "Accidents follow predictable patterns and can be prevented",
            "more training prevents all errors": "Training helps but system design is equally important",
            "experienced workers don't make mistakes": "Experience can lead to complacency and shortcuts"
        }

        # Critical HP principles that must be accurate
        self.critical_principles = [
            "error precursors",
            "latent conditions",
            "active triggers",
            "swiss cheese model",
            "organizational drift",
            "system-induced errors"
        ]

    def _load_hp_knowledge(self) -> Dict:
        """Load the HP knowledge base"""
        try:
            with open(self.knowledge_base_path, 'r', encoding='utf-8') as f:
                kb = json.load(f)
                print(f"📚 Loaded HP knowledge base: {len(kb.get('concepts', {}))} concepts, {len(kb.get('definitions', {}))} definitions")
                return kb
        except Exception as e:
            print(f"❌ Error loading HP knowledge base: {e}")
            return {"concepts": {}, "definitions": {}}

    def validate_explanation(self, explanation: str, key_concepts: List[str], slide_context: Dict = None) -> ValidationResult:
        """Validate an explanation against HP knowledge base"""

        print(f"🔍 Validating explanation with {len(key_concepts)} concepts...")

        # Step 1: Check for critical misconceptions
        misconception_issues = self._check_misconceptions(explanation)

        # Step 2: Validate each concept mentioned
        concept_issues, validated_concepts = self._validate_concepts(explanation, key_concepts)

        # Step 3: Check for missing critical concepts
        missing_issues, missing_concepts = self._check_missing_concepts(explanation, key_concepts)

        # Step 4: Validate factual accuracy
        factual_issues = self._check_factual_accuracy(explanation, key_concepts)

        # Step 5: Check consistency with HP principles
        consistency_issues = self._check_principle_consistency(explanation)

        # Combine all issues
        all_issues = misconception_issues + concept_issues + missing_issues + factual_issues + consistency_issues

        # Calculate overall status and confidence
        status, confidence = self._calculate_validation_status(all_issues, validated_concepts, key_concepts)

        # Calculate concept coverage
        coverage = len(validated_concepts) / len(key_concepts) if key_concepts else 1.0

        # Generate suggestions
        suggestions = self._generate_suggestions(all_issues, missing_concepts, status)

        result = ValidationResult(
            status=status,
            overall_confidence=confidence,
            concept_coverage=coverage,
            issues=all_issues,
            validated_concepts=validated_concepts,
            missing_concepts=missing_concepts,
            suggestions=suggestions
        )

        print(f"✅ Validation complete: {status.value} ({confidence:.1%} confidence)")

        return result

    def _check_misconceptions(self, explanation: str) -> List[ValidationIssue]:
        """Check for common HP misconceptions in the explanation"""
        issues = []
        explanation_lower = explanation.lower()

        for misconception, correction in self.common_misconceptions.items():
            if misconception.lower() in explanation_lower:
                issue = ValidationIssue(
                    issue_type="misconception",
                    severity=ValidationSeverity.HIGH,
                    description=f"Contains common misconception: '{misconception}'",
                    suggested_fix=f"Replace with: {correction}",
                    source_reference="HP Best Practices",
                    confidence=0.9
                )
                issues.append(issue)

        return issues

    def _validate_concepts(self, explanation: str, key_concepts: List[str]) -> Tuple[List[ValidationIssue], List[str]]:
        """Validate that concepts are correctly explained"""
        issues = []
        validated_concepts = []
        explanation_lower = explanation.lower()

        for concept in key_concepts:
            # Check if concept is mentioned in explanation
            if concept.lower() not in explanation_lower:
                continue

            # Look up correct definition
            correct_definition = self._get_concept_definition(concept)

            if correct_definition:
                # Check if explanation aligns with definition
                alignment_score = self._check_definition_alignment(explanation, concept, correct_definition)

                if alignment_score >= 0.7:
                    validated_concepts.append(concept)
                elif alignment_score >= 0.4:
                    issue = ValidationIssue(
                        issue_type="concept_misalignment",
                        severity=ValidationSeverity.MEDIUM,
                        description=f"Concept '{concept}' may not be accurately explained",
                        suggested_fix=f"Review definition: {correct_definition[:100]}...",
                        source_reference=self._get_concept_source(concept),
                        confidence=0.7
                    )
                    issues.append(issue)
                else:
                    issue = ValidationIssue(
                        issue_type="concept_error",
                        severity=ValidationSeverity.HIGH,
                        description=f"Concept '{concept}' appears to be incorrectly explained",
                        suggested_fix=f"Correct definition: {correct_definition[:100]}...",
                        source_reference=self._get_concept_source(concept),
                        confidence=0.8
                    )
                    issues.append(issue)
            else:
                # Concept not in our knowledge base
                issue = ValidationIssue(
                    issue_type="unknown_concept",
                    severity=ValidationSeverity.LOW,
                    description=f"Cannot validate concept '{concept}' - not in knowledge base",
                    suggested_fix="Review concept against HP source materials",
                    source_reference=None,
                    confidence=0.5
                )
                issues.append(issue)

        return issues, validated_concepts

    def _check_missing_concepts(self, explanation: str, expected_concepts: List[str]) -> Tuple[List[ValidationIssue], List[str]]:
        """Check for critical concepts that should be mentioned but aren't"""
        issues = []
        missing_concepts = []
        explanation_lower = explanation.lower()

        # Check for critical HP concepts that should be present
        for critical_concept in self.critical_principles:
            if critical_concept in expected_concepts:
                if critical_concept.lower() not in explanation_lower:
                    missing_concepts.append(critical_concept)

                    issue = ValidationIssue(
                        issue_type="missing_critical_concept",
                        severity=ValidationSeverity.HIGH,
                        description=f"Missing critical HP concept: '{critical_concept}'",
                        suggested_fix=f"Add explanation of {critical_concept}",
                        source_reference=self._get_concept_source(critical_concept),
                        confidence=0.9
                    )
                    issues.append(issue)

        return issues, missing_concepts

    def _check_factual_accuracy(self, explanation: str, concepts: List[str]) -> List[ValidationIssue]:
        """Check for factual accuracy against HP knowledge"""
        issues = []

        # Common factual errors to check for
        factual_checks = {
            "100% prevention": "No system can prevent 100% of errors",
            "eliminate human error": "Human error cannot be eliminated, only reduced",
            "blame individuals": "HP focuses on systems, not individual blame",
            "single cause": "Incidents typically have multiple contributing factors"
        }

        explanation_lower = explanation.lower()

        for error_phrase, correction in factual_checks.items():
            if error_phrase in explanation_lower:
                issue = ValidationIssue(
                    issue_type="factual_error",
                    severity=ValidationSeverity.CRITICAL,
                    description=f"Factual error detected: '{error_phrase}'",
                    suggested_fix=correction,
                    source_reference="HP Fundamentals",
                    confidence=0.95
                )
                issues.append(issue)

        return issues

    def _check_principle_consistency(self, explanation: str) -> List[ValidationIssue]:
        """Check consistency with core HP principles"""
        issues = []
        explanation_lower = explanation.lower()

        # HP principles that should be consistent
        principles = {
            "systems thinking": ["system", "process", "organization"],
            "non-punitive": ["blame", "fault", "punishment"],
            "learning culture": ["learn", "improve", "feedback"],
            "proactive": ["prevent", "anticipate", "early warning"]
        }

        # Check for principle violations
        if "blame" in explanation_lower and "individual" in explanation_lower:
            issue = ValidationIssue(
                issue_type="principle_violation",
                severity=ValidationSeverity.HIGH,
                description="Explanation may promote blame culture",
                suggested_fix="Focus on system factors rather than individual blame",
                source_reference="HP Culture Principles",
                confidence=0.8
            )
            issues.append(issue)

        return issues

    def _get_concept_definition(self, concept: str) -> Optional[str]:
        """Get the definition of a concept from knowledge base"""
        definitions = self.hp_knowledge.get("definitions", {})

        # Direct lookup
        if concept in definitions:
            def_data = definitions[concept]
            if isinstance(def_data, list) and def_data:
                return def_data[0].get("definition", "")
            elif isinstance(def_data, dict):
                return def_data.get("definition", "")
            elif isinstance(def_data, str):
                return def_data

        # Case-insensitive lookup
        for key, value in definitions.items():
            if key.lower() == concept.lower():
                if isinstance(value, list) and value:
                    return value[0].get("definition", "")
                elif isinstance(value, dict):
                    return value.get("definition", "")
                elif isinstance(value, str):
                    return value

        return None

    def _get_concept_source(self, concept: str) -> Optional[str]:
        """Get the source reference for a concept"""
        definitions = self.hp_knowledge.get("definitions", {})

        for key, value in definitions.items():
            if key.lower() == concept.lower():
                if isinstance(value, list) and value:
                    return value[0].get("source", "HP Knowledge Base")
                elif isinstance(value, dict):
                    return value.get("source", "HP Knowledge Base")

        return "HP Knowledge Base"

    def _check_definition_alignment(self, explanation: str, concept: str, correct_definition: str) -> float:
        """Check how well the explanation aligns with the correct definition"""

        # Extract sentences that mention the concept
        sentences = explanation.split('.')
        relevant_sentences = [s for s in sentences if concept.lower() in s.lower()]

        if not relevant_sentences:
            return 0.0

        relevant_text = '. '.join(relevant_sentences).lower()
        correct_definition = correct_definition.lower()

        # Simple keyword overlap check
        def_words = set(correct_definition.split())
        explanation_words = set(relevant_text.split())

        # Remove common words
        common_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should'}

        def_words = def_words - common_words
        explanation_words = explanation_words - common_words

        if not def_words:
            return 0.5  # Neutral if no meaningful words

        # Calculate overlap
        overlap = len(def_words & explanation_words)
        alignment_score = overlap / len(def_words)

        return min(alignment_score, 1.0)

    def _calculate_validation_status(self, issues: List[ValidationIssue], validated_concepts: List[str], total_concepts: List[str]) -> Tuple[ValidationStatus, float]:
        """Calculate overall validation status and confidence"""

        # Check for critical issues
        critical_issues = [i for i in issues if i.severity == ValidationSeverity.CRITICAL]
        high_issues = [i for i in issues if i.severity == ValidationSeverity.HIGH]

        if critical_issues:
            return ValidationStatus.ERROR, 0.1

        if len(high_issues) >= 3:
            return ValidationStatus.INCONSISTENT, 0.3

        # Calculate coverage
        coverage = len(validated_concepts) / len(total_concepts) if total_concepts else 1.0

        if coverage >= 0.8 and len(high_issues) == 0:
            return ValidationStatus.VALIDATED, 0.9
        elif coverage >= 0.5 and len(high_issues) <= 1:
            return ValidationStatus.PARTIAL, 0.7
        elif not self.hp_knowledge.get("concepts") or not self.hp_knowledge.get("definitions"):
            return ValidationStatus.INSUFFICIENT, 0.4
        else:
            return ValidationStatus.INCONSISTENT, 0.4

    def _generate_suggestions(self, issues: List[ValidationIssue], missing_concepts: List[str], status: ValidationStatus) -> List[str]:
        """Generate actionable suggestions for improvement"""
        suggestions = []

        # Critical issues first
        critical_issues = [i for i in issues if i.severity == ValidationSeverity.CRITICAL]
        for issue in critical_issues:
            suggestions.append(f"CRITICAL: {issue.suggested_fix}")

        # High priority issues
        high_issues = [i for i in issues if i.severity == ValidationSeverity.HIGH]
        for issue in high_issues[:3]:  # Limit to top 3
            suggestions.append(f"HIGH: {issue.suggested_fix}")

        # Missing concepts
        if missing_concepts:
            suggestions.append(f"Add missing concepts: {', '.join(missing_concepts[:3])}")

        # Status-specific suggestions
        if status == ValidationStatus.INSUFFICIENT:
            suggestions.append("Consider adding more specific HP concepts and examples")

        if not suggestions:
            suggestions.append("Content appears well-aligned with HP principles")

        return suggestions

    def validate_concept_definition(self, concept: str, provided_definition: str) -> ValidationResult:
        """Validate a specific concept definition"""

        print(f"🔍 Validating definition of '{concept}'...")

        correct_definition = self._get_concept_definition(concept)

        if not correct_definition:
            issue = ValidationIssue(
                issue_type="unknown_concept",
                severity=ValidationSeverity.MEDIUM,
                description=f"Concept '{concept}' not found in knowledge base",
                suggested_fix="Verify concept name and spelling",
                source_reference=None,
                confidence=0.8
            )
            return ValidationResult(
                status=ValidationStatus.INSUFFICIENT,
                overall_confidence=0.3,
                concept_coverage=0.0,
                issues=[issue],
                validated_concepts=[],
                missing_concepts=[concept],
                suggestions=["Check HP source materials for correct definition"]
            )

        # Check alignment
        alignment_score = self._check_definition_alignment(provided_definition, concept, correct_definition)

        issues = []
        if alignment_score < 0.7:
            issue = ValidationIssue(
                issue_type="definition_mismatch",
                severity=ValidationSeverity.HIGH if alignment_score < 0.4 else ValidationSeverity.MEDIUM,
                description=f"Definition doesn't align well with HP knowledge base",
                suggested_fix=f"Reference: {correct_definition[:150]}...",
                source_reference=self._get_concept_source(concept),
                confidence=0.8
            )
            issues.append(issue)

        status = ValidationStatus.VALIDATED if alignment_score >= 0.7 else ValidationStatus.PARTIAL
        confidence = alignment_score

        return ValidationResult(
            status=status,
            overall_confidence=confidence,
            concept_coverage=1.0 if alignment_score >= 0.7 else 0.5,
            issues=issues,
            validated_concepts=[concept] if alignment_score >= 0.7 else [],
            missing_concepts=[],
            suggestions=["Definition aligns with HP knowledge"] if alignment_score >= 0.7 else ["Review and align definition with HP knowledge base"]
        )

if __name__ == "__main__":
    # Test the Knowledge Validation Skill
    validator = KnowledgeValidationSkill()

    # Test explanation
    test_explanation = """
    Error precursors are warning signs that mistakes might happen. These are conditions or events that increase the likelihood of human error.
    When combined with active triggers, they can result in unwanted events. Understanding these precursors helps prevent incidents.
    """

    test_concepts = ["error precursor", "active trigger", "human error"]

    print("🧪 Testing Knowledge Validation:")
    result = validator.validate_explanation(test_explanation, test_concepts)

    print(f"\n📊 Validation Results:")
    print(f"   Status: {result.status.value}")
    print(f"   Confidence: {result.overall_confidence:.1%}")
    print(f"   Concept coverage: {result.concept_coverage:.1%}")
    print(f"   Issues found: {len(result.issues)}")

    if result.issues:
        print(f"\n⚠️  Issues:")
        for issue in result.issues:
            print(f"   {issue.severity.value.upper()}: {issue.description}")

    print(f"\n✅ Validated concepts: {result.validated_concepts}")

    if result.suggestions:
        print(f"\n💡 Suggestions:")
        for suggestion in result.suggestions:
            print(f"   - {suggestion}")

    # Test specific concept validation
    print(f"\n🧪 Testing concept definition validation:")
    concept_result = validator.validate_concept_definition(
        "error precursor",
        "Things that warn us about possible mistakes"
    )
    print(f"   Status: {concept_result.status.value}")
    print(f"   Confidence: {concept_result.overall_confidence:.1%}")