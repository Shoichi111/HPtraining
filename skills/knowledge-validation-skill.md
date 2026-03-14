# Knowledge Validation Skill

## Purpose
Ensures all slide concepts exist in the HP knowledge base before processing, maintaining source material fidelity and preventing inaccurate explanations.

## Responsibilities

### 1. Concept Verification
- Validate slide concepts against HP theory documents
- Confirm definitional accuracy before explanation
- Identify concepts missing from knowledge base
- Ensure consistent concept interpretation across modules

### 2. Knowledge Gap Detection
- Flag concepts not found in HP knowledge base
- Report missing definitions or explanations
- Request additional source materials when needed
- Prevent processing of unvalidated concepts

### 3. Consistency Enforcement
- Ensure same concepts explained consistently across modules
- Validate concept relationships and hierarchies
- Check for contradictions or conflicts
- Maintain authoritative source adherence

## Validation Process

### 1. Concept Extraction
- Parse slide content for HP-related concepts
- Identify key terms and principles
- Extract learning objectives and goals
- Catalog all concepts requiring validation

### 2. Knowledge Base Lookup
- Search HP Knowledge Skill database for concepts
- Verify concept definitions exist
- Check for related and prerequisite concepts
- Assess concept coverage completeness

### 3. Validation Decision
- VALIDATED: Concept found with complete information
- PARTIAL: Concept found but incomplete information
- NOT_FOUND: Concept missing from knowledge base
- CONFLICTED: Multiple conflicting definitions found

## Input Requirements
- Slide content from Slide Processing Skill
- Concept queries for validation
- HP knowledge base access via HP Knowledge Skill

## Validation Criteria

### Concept Validation Requirements
- **Definition Present**: Clear, authoritative definition exists
- **Context Available**: Sufficient context for explanation
- **Consistency**: No conflicts with other validated concepts
- **Completeness**: Adequate information for plain language translation

### Knowledge Gap Indicators
- Concept mentioned but not defined
- Insufficient detail for plain language explanation
- Conflicting information across sources
- Missing prerequisite concepts

## Output Format
```
Validation Result {
  concept: string
  validation_status: VALIDATED|PARTIAL|NOT_FOUND|CONFLICTED
  source_reference: string
  confidence_level: high|medium|low
  gap_description: string (if applicable)
  recommended_action: string
}
```

## Error Handling
- Never approve concepts without validation
- Report all knowledge gaps immediately
- Request user input for missing concepts
- Flag conflicting definitions for resolution
- Default to NOT_FOUND when uncertain

## Gap Resolution Process
When knowledge gaps identified:
1. **Report Gap**: Alert Workflow Agent of missing concept
2. **Request Materials**: Ask user for additional HP documentation
3. **Pause Processing**: Hold slide processing until gap resolved
4. **Update Knowledge**: Integrate new materials via HP Knowledge Skill
5. **Re-validate**: Confirm concept now validated before proceeding

## Quality Standards
- 100% validation required before explanation generation
- No assumptions or extrapolations beyond source material
- Complete audit trail of validation decisions
- Immediate escalation of validation failures

## Integration Points
- **HP Knowledge Skill**: Primary source for concept validation
- **Slide Processing Skill**: Provides concepts requiring validation
- **Teaching Translation Skill**: Receives validation approval before processing
- **Workflow Agent**: Receives gap reports and validation status
- **Quality Assurance Skill**: Validates the validation process integrity