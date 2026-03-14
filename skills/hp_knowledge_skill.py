#!/usr/bin/env python3
"""
HP Knowledge Skill - Builds comprehensive HP knowledge base from theory documents
"""

import os
import json
import PyPDF2
from pathlib import Path
from typing import Dict, List, Set, Optional
import re
from datetime import datetime

class HPKnowledgeSkill:
    def __init__(self, knowledge_base_path: str = "data/knowledge-base", facilitator_guides_path: str = "data/facilitator-guides"):
        self.knowledge_base_path = Path(knowledge_base_path)
        self.facilitator_guides_path = Path(facilitator_guides_path)
        self.concepts = {}
        self.definitions = {}
        self.principles = {}
        self.relationships = {}
        self.source_documents = []
        self.knowledge_index = {}

        # Load existing knowledge base if available
        self._load_existing_knowledge_base()

    def load_knowledge_base(self) -> Dict:
        """Load and process all HP theory documents and facilitator guides"""
        print("🔄 Loading HP Knowledge Base from Theory Documents AND Facilitator Guides...")

        # Process theory documents first
        if self.knowledge_base_path.exists():
            pdf_files = list(self.knowledge_base_path.glob("*.pdf"))
            print(f"📚 Found {len(pdf_files)} HP theory documents")

            for pdf_file in pdf_files:
                print(f"   Processing: {pdf_file.name}")
                try:
                    content = self._extract_pdf_content(pdf_file)
                    self._process_document_content(content, pdf_file.name, source_type="theory")
                    self.source_documents.append(pdf_file.name)
                except Exception as e:
                    print(f"   ⚠️  Error processing {pdf_file.name}: {str(e)}")
                    continue
        else:
            print("⚠️  Knowledge base path not found, skipping theory documents")

        # Process facilitator guides
        if self.facilitator_guides_path.exists():
            guide_files = list(self.facilitator_guides_path.glob("*.pdf"))
            print(f"📖 Found {len(guide_files)} HP facilitator guides")

            for guide_file in guide_files:
                print(f"   Processing: {guide_file.name}")
                try:
                    content = self._extract_pdf_content(guide_file)
                    self._process_facilitator_guide_content(content, guide_file.name)
                    self.source_documents.append(f"{guide_file.name} (facilitator guide)")
                except Exception as e:
                    print(f"   ⚠️  Error processing {guide_file.name}: {str(e)}")
                    continue
        else:
            print("⚠️  Facilitator guides path not found, skipping facilitator guides")

        self._build_knowledge_index()
        self._save_knowledge_base()

        print(f"✅ Enhanced knowledge base built successfully!")
        print(f"   📝 {len(self.concepts)} concepts identified")
        print(f"   📖 {len(self.definitions)} definitions extracted")
        print(f"   🎯 {len(self.principles)} principles cataloged")
        print(f"   📚 {len(self.source_documents)} total documents processed")

        return {
            "concepts": self.concepts,
            "definitions": self.definitions,
            "principles": self.principles,
            "source_documents": self.source_documents
        }

    def _extract_pdf_content(self, pdf_path: Path) -> str:
        """Extract text content from PDF file"""
        content = ""

        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)

                for page_num, page in enumerate(pdf_reader.pages):
                    try:
                        page_text = page.extract_text()
                        if page_text:
                            content += f"\n--- Page {page_num + 1} ---\n{page_text}"
                    except Exception as e:
                        print(f"      Error reading page {page_num + 1}: {str(e)}")
                        continue

        except Exception as e:
            print(f"      Failed to open PDF: {str(e)}")
            raise

        return content

    def _process_document_content(self, content: str, document_name: str, source_type: str = "theory"):
        """Process document content to extract HP concepts and knowledge"""

        # Comprehensive HP terms library - organized by category
        core_hp_terms = [
            "human performance", "human factors", "error management", "error prevention",
            "situational awareness", "risk perception", "performance modes", "cognitive load"
        ]

        error_related_terms = [
            "error precursors", "error traps", "latent conditions", "active trigger",
            "organizational drift", "drift", "resident pathogens", "system-induced error",
            "human error", "active failures", "swiss cheese model"
        ]

        organizational_terms = [
            "learning organization", "event learning teams", "learning teams",
            "organizational factors", "safety culture", "leadership", "communication",
            "teamwork", "continuous improvement"
        ]

        performance_terms = [
            "performance shaping factors", "individual factors", "task factors",
            "environmental factors", "defense in depth", "consequence controls",
            "skill-based", "rule-based", "knowledge-based"
        ]

        safety_terms = [
            "SIF", "serious injury fatality", "leading indicators", "hindsight bias",
            "root cause analysis", "event learning", "good catch"
        ]

        # Combine all HP terms
        all_hp_terms = core_hp_terms + error_related_terms + organizational_terms + performance_terms + safety_terms

        # Priority 1: Extract from glossary if this is the glossary document
        if "glossary" in document_name.lower():
            self._extract_glossary_definitions(content, document_name)

        # Priority 2: Extract known HP terms
        for term in all_hp_terms:
            self._extract_concept_info(content, term, document_name)

        # Priority 3: Extract general definitions and principles
        self._extract_definitions(content, document_name)
        self._extract_principles(content, document_name)

        # Priority 4: Extract HP frameworks and models
        self._extract_frameworks_and_models(content, document_name)

    def _process_facilitator_guide_content(self, content: str, document_name: str):
        """Process facilitator guide content for HP concepts embedded in slides and notes"""

        # First find all "Slide X" patterns to extract individual slide content
        slide_pattern = r'Slide\s+(\d+)\s+([^\n]*?)(?:\s+Suggested time:|$|\n)'
        slide_matches = list(re.finditer(slide_pattern, content, re.IGNORECASE | re.MULTILINE))

        print(f"      Found {len(slide_matches)} slides to process for concepts")

        # Process each slide's content for HP concepts
        for i, match in enumerate(slide_matches):
            slide_number = int(match.group(1))
            slide_title = match.group(2).strip()

            # Extract slide content
            start_pos = match.start()
            if i + 1 < len(slide_matches):
                end_pos = slide_matches[i + 1].start()
            else:
                end_pos = len(content)

            slide_content = content[start_pos:end_pos]

            # Look for HP concepts in this specific slide
            self._extract_slide_concepts(slide_content, slide_number, slide_title, document_name)

        # Also process the full document for general HP concepts
        self._process_document_content(content, document_name, source_type="facilitator")

    def _extract_slide_concepts(self, slide_content: str, slide_number: int, slide_title: str, document_name: str):
        """Extract HP concepts from individual slide content and facilitator notes"""

        # Enhanced HP terms for slide context
        slide_hp_terms = [
            "human performance", "error precursors", "latent conditions", "active trigger",
            "organizational drift", "drift", "resident pathogens", "system-induced error",
            "swiss cheese model", "error traps", "performance modes", "human factors",
            "situational awareness", "hindsight bias", "event learning teams",
            "SIF", "leading indicators", "defense in depth", "barrier model",
            "reason model", "defensive layers", "pathogen", "endemic problem",
            "system failure", "design flaw", "holes in defense"
        ]

        slide_source = f"{document_name} (Slide {slide_number})"

        # Look for concepts in slide title
        title_lower = slide_title.lower()
        for term in slide_hp_terms:
            if term.lower() in title_lower:
                self._add_slide_concept(term, slide_title, slide_source)

        # Look for concepts in slide content and facilitator notes
        content_lower = slide_content.lower()
        for term in slide_hp_terms:
            if term.lower() in content_lower:
                # Extract the paragraph containing this concept
                paragraphs = slide_content.split('\n\n')
                for para in paragraphs:
                    if term.lower() in para.lower() and len(para.strip()) > 50:
                        self._add_slide_concept(term, para.strip(), slide_source)
                        break

    def _add_slide_concept(self, concept: str, context: str, source: str):
        """Add a concept found in slide content to the knowledge base"""

        if concept not in self.concepts:
            self.concepts[concept] = {
                "descriptions": [],
                "sources": [],
                "related_concepts": set()
            }

        # Avoid duplicates
        if context not in self.concepts[concept]["descriptions"]:
            self.concepts[concept]["descriptions"].append(context)
            self.concepts[concept]["sources"].append(source)


    def _extract_concept_info(self, content: str, concept: str, document_name: str):
        """Extract information about a specific concept from content"""
        concept_lower = concept.lower()
        content_lower = content.lower()

        if concept_lower in content_lower:
            # Find paragraphs containing the concept
            paragraphs = content.split('\n\n')
            relevant_paragraphs = []

            for para in paragraphs:
                if concept_lower in para.lower():
                    relevant_paragraphs.append(para.strip())

            if relevant_paragraphs:
                if concept not in self.concepts:
                    self.concepts[concept] = {
                        "descriptions": [],
                        "sources": [],
                        "related_concepts": set()
                    }

                for para in relevant_paragraphs[:3]:  # Limit to top 3 most relevant
                    if para and len(para) > 50:  # Only substantial paragraphs
                        self.concepts[concept]["descriptions"].append(para)
                        self.concepts[concept]["sources"].append(document_name)

    def _extract_definitions(self, content: str, document_name: str):
        """Extract formal definitions from content"""

        # Patterns for definitions
        definition_patterns = [
            r'([A-Z][^:]+):\s*([^\.]+\.)',  # "Term: Definition."
            r'([A-Z][^\.]+)\s+is\s+defined\s+as\s+([^\.]+\.)',  # "Term is defined as definition."
            r'([A-Z][^\.]+)\s+means\s+([^\.]+\.)',  # "Term means definition."
        ]

        for pattern in definition_patterns:
            matches = re.finditer(pattern, content, re.MULTILINE)
            for match in matches:
                term = match.group(1).strip()
                definition = match.group(2).strip()

                if len(term) < 100 and len(definition) > 20:  # Reasonable length constraints
                    if term not in self.definitions:
                        self.definitions[term] = []

                    self.definitions[term].append({
                        "definition": definition,
                        "source": document_name
                    })

    def _extract_principles(self, content: str, document_name: str):
        """Extract HP principles from content"""

        # Look for numbered principles or bulleted principles
        principle_patterns = [
            r'(\d+\.?\s*[A-Z][^\.]+principles?[^\.]*\.)',
            r'(Principle\s*\d*:?\s*[^\.]+\.)',
            r'(•\s*[A-Z][^\.]*principle[^\.]*\.)',
        ]

        for pattern in principle_patterns:
            matches = re.finditer(pattern, content, re.IGNORECASE | re.MULTILINE)
            for match in matches:
                principle = match.group(1).strip()

                if len(principle) > 30 and len(principle) < 500:  # Reasonable length
                    principle_key = f"principle_{len(self.principles) + 1}"
                    self.principles[principle_key] = {
                        "text": principle,
                        "source": document_name
                    }

    def _build_knowledge_index(self):
        """Build searchable index of all knowledge"""
        self.knowledge_index = {
            "concepts": list(self.concepts.keys()),
            "definition_terms": list(self.definitions.keys()),
            "principles_count": len(self.principles)
        }

    def _save_knowledge_base(self):
        """Save processed knowledge base to JSON file"""
        # Convert sets to lists for JSON serialization
        concepts_serializable = {}
        for concept, data in self.concepts.items():
            concepts_serializable[concept] = {
                "descriptions": data["descriptions"],
                "sources": data["sources"],
                "related_concepts": list(data["related_concepts"])
            }

        knowledge_data = {
            "created_at": datetime.now().isoformat(),
            "concepts": concepts_serializable,
            "definitions": self.definitions,
            "principles": self.principles,
            "source_documents": self.source_documents,
            "knowledge_index": self.knowledge_index
        }

        output_path = Path("data/hp_knowledge_base.json")
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(knowledge_data, f, indent=2, ensure_ascii=False)

        print(f"💾 Knowledge base saved to: {output_path}")

    def _extract_glossary_definitions(self, content: str, document_name: str):
        """Extract definitions from glossary document with structured term-definition format"""

        # Split content into lines for processing
        lines = content.split('\n')

        for i, line in enumerate(lines):
            line = line.strip()
            if not line:
                continue

            # Pattern 1: "Term – definition" (em dash)
            if ' – ' in line and len(line) > 10:
                parts = line.split(' – ', 1)
                if len(parts) == 2:
                    term = parts[0].strip()
                    definition = parts[1].strip()

                    # Look for continuation on next lines
                    j = i + 1
                    while j < len(lines) and lines[j].strip() and not ' – ' in lines[j]:
                        definition += ' ' + lines[j].strip()
                        j += 1

                    self._add_definition(term, definition, document_name)

            # Pattern 2: "Term - definition" (hyphen)
            elif ' - ' in line and len(line) > 10 and not line.startswith('-'):
                parts = line.split(' - ', 1)
                if len(parts) == 2:
                    term = parts[0].strip()
                    definition = parts[1].strip()
                    self._add_definition(term, definition, document_name)

    def _extract_frameworks_and_models(self, content: str, document_name: str):
        """Extract HP frameworks, models, and structured approaches"""

        frameworks = [
            "swiss cheese model", "reason model", "reason's model",
            "heinrich model", "jenga model", "iceberg model",
            "event learning teams", "ELT", "wall of discovery",
            "six principles", "6 principles", "performance modes"
        ]

        for framework in frameworks:
            framework_lower = framework.lower()
            if framework_lower in content.lower():
                # Find paragraphs containing the framework
                paragraphs = content.split('\n\n')
                for para in paragraphs:
                    if framework_lower in para.lower() and len(para) > 100:
                        if framework not in self.concepts:
                            self.concepts[framework] = {
                                "descriptions": [],
                                "sources": [],
                                "related_concepts": set()
                            }

                        self.concepts[framework]["descriptions"].append(para.strip())
                        self.concepts[framework]["sources"].append(document_name)
                        break

    def _add_definition(self, term: str, definition: str, document_name: str):
        """Add a term-definition pair to the definitions collection"""

        if len(term) < 3 or len(definition) < 10:
            return  # Skip very short terms or definitions

        # Clean up term
        term = re.sub(r'^[•\-\*\s]+', '', term)  # Remove bullet points
        term = term.strip()

        if term and definition:
            if term not in self.definitions:
                self.definitions[term] = []

            self.definitions[term].append({
                "definition": definition,
                "source": document_name
            })

            # Also add to concepts for validation
            if term not in self.concepts:
                self.concepts[term] = {
                    "descriptions": [definition],
                    "sources": [document_name],
                    "related_concepts": set()
                }

    def _load_existing_knowledge_base(self):
        """Load existing knowledge base from JSON file if it exists"""
        kb_file = Path("data/hp_knowledge_base.json")
        if kb_file.exists():
            try:
                import json
                with open(kb_file, 'r', encoding='utf-8') as f:
                    kb_data = json.load(f)

                self.concepts = kb_data.get('concepts', {})
                self.definitions = kb_data.get('definitions', {})
                self.principles = kb_data.get('principles', {})
                self.source_documents = kb_data.get('source_documents', [])
                self.knowledge_index = kb_data.get('knowledge_index', {})

                # Convert related_concepts back to sets
                for concept_data in self.concepts.values():
                    concept_data['related_concepts'] = set(concept_data.get('related_concepts', []))

                print(f"📚 Loaded existing knowledge base: {len(self.concepts)} concepts, {len(self.definitions)} definitions")
            except Exception as e:
                print(f"⚠️  Could not load existing knowledge base: {e}")

    def validate_concept(self, concept: str) -> Dict:
        """Validate if a concept exists in the knowledge base"""
        concept_lower = concept.lower()

        # Check exact matches
        for known_concept in self.concepts.keys():
            if concept_lower == known_concept.lower():
                return {
                    "validation_status": "VALIDATED",
                    "concept": known_concept,
                    "source_reference": self.concepts[known_concept]["sources"],
                    "confidence_level": "high",
                    "descriptions": self.concepts[known_concept]["descriptions"]
                }

        # Check partial matches
        for known_concept in self.concepts.keys():
            if concept_lower in known_concept.lower() or known_concept.lower() in concept_lower:
                return {
                    "validation_status": "PARTIAL",
                    "concept": known_concept,
                    "source_reference": self.concepts[known_concept]["sources"],
                    "confidence_level": "medium",
                    "descriptions": self.concepts[known_concept]["descriptions"]
                }

        # Check definitions
        for term in self.definitions.keys():
            if concept_lower in term.lower() or term.lower() in concept_lower:
                return {
                    "validation_status": "VALIDATED",
                    "concept": term,
                    "source_reference": [d["source"] for d in self.definitions[term]],
                    "confidence_level": "high",
                    "definitions": self.definitions[term]
                }

        return {
            "validation_status": "NOT_FOUND",
            "concept": concept,
            "confidence_level": "low",
            "gap_description": f"Concept '{concept}' not found in HP knowledge base",
            "recommended_action": "Request additional HP documentation"
        }

if __name__ == "__main__":
    # Test the HP Knowledge Skill
    hp_skill = HPKnowledgeSkill()

    try:
        knowledge_base = hp_skill.load_knowledge_base()

        # Test concept validation
        test_concepts = ["human performance", "error management", "situational awareness"]
        print("\n🧪 Testing concept validation:")

        for concept in test_concepts:
            result = hp_skill.validate_concept(concept)
            print(f"   {concept}: {result['validation_status']}")

    except Exception as e:
        print(f"❌ Error: {str(e)}")