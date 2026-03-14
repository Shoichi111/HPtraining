# Quality Assurance Skill

## Purpose
Validates the completeness, accuracy, and quality of all generated slide explanations before they are added to module files.

## Responsibilities

### 1. Content Quality Validation
- Verify explanations meet grade 8 readability standards
- Ensure concept accuracy and completeness
- Validate real-life examples are appropriate and clear
- Check instructor guidance is actionable and specific

### 2. Structure and Format Validation
- Confirm all required output sections are present
- Verify consistent formatting across explanations
- Validate slide numbering and module assignment
- Ensure proper markdown structure and syntax

### 3. Source Fidelity Checking
- Verify explanations align with HP knowledge base
- Confirm facilitator insights accurately reflect notes
- Validate no information was added beyond source materials
- Check concept consistency across related slides

### 4. Instructor Readiness Assessment
- Ensure explanations provide instructor confidence
- Verify teaching guidance is practical and clear
- Confirm potential challenges are addressed
- Validate examples enhance rather than confuse understanding

## Quality Criteria

### Content Standards
- **Accuracy**: All concepts match HP knowledge base exactly
- **Completeness**: All essential information included
- **Clarity**: Grade 8 readability maintained throughout
- **Relevance**: All content directly supports slide learning objectives

### Format Standards
- **Structure**: All required sections present and properly formatted
- **Consistency**: Uniform style and approach across explanations
- **Navigation**: Clear slide identification and module organization
- **Readability**: Proper markdown formatting and visual organization

### Instructor Utility Standards
- **Confidence**: Instructor can teach confidently with explanation
- **Practicality**: Teaching guidance is specific and actionable
- **Completeness**: All facilitator insights properly incorporated
- **Accessibility**: Examples and language appropriate for target audience

## Validation Process

### 1. Automated Checks
- Verify all required sections present
- Check markdown syntax and formatting
- Validate slide numbering sequence
- Confirm module assignment accuracy

### 2. Content Review
- Compare explanation against source materials
- Verify concept accuracy with HP Knowledge Skill
- Check reading level and language simplicity
- Validate example appropriateness and clarity

### 3. Instructor Utility Assessment
- Evaluate teaching guidance specificity
- Check facilitator insight integration
- Assess potential challenge preparation
- Verify confidence-building elements present

### 4. Final Validation
- Complete quality scorecard for explanation
- Document any identified issues
- Approve for module file addition or flag for revision

## Input Requirements
- Complete slide explanation from Teaching Translation Skill
- Source slide content and facilitator notes for comparison
- HP knowledge base access for accuracy verification
- Quality standards and criteria documentation

## Output Format
```
Quality Assessment {
  explanation_id: string
  overall_status: APPROVED|REQUIRES_REVISION|REJECTED
  quality_scores: {
    accuracy: integer (1-10)
    completeness: integer (1-10)
    clarity: integer (1-10)
    instructor_utility: integer (1-10)
  }
  issues_identified: array
  recommendations: array
  approval_timestamp: datetime
}
```

## Error Handling
- Never approve explanations with identified accuracy issues
- Flag incomplete or unclear explanations for revision
- Report systemic quality issues to Workflow Agent
- Request source material clarification when needed
- Escalate unresolvable quality concerns to user

## Revision Process
When quality issues identified:
1. **Document Issues**: Clearly describe all problems found
2. **Provide Recommendations**: Specific suggestions for improvement
3. **Return for Revision**: Send back to Teaching Translation Skill
4. **Re-validate**: Review revised explanation against standards
5. **Approve or Escalate**: Approve if resolved, escalate if persistent

## Quality Metrics
- Target 95% first-pass approval rate
- Maximum 2 revision cycles per explanation
- 100% accuracy requirement (no exceptions)
- Grade 8 readability compliance required

## Integration Points
- **Teaching Translation Skill**: Receives quality feedback and revision requests
- **HP Knowledge Skill**: Validates concept accuracy
- **Workflow Agent**: Receives quality status and escalation reports
- **All Skills**: Monitors for systemic quality patterns