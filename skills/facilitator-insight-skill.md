# Facilitator Insight Skill

## Purpose
Analyzes facilitator notes to extract teaching wisdom, delivery techniques, and pedagogical insights that help instructors teach slides effectively.

## Responsibilities

### 1. Teaching Technique Extraction
- Identify delivery methods and approaches
- Extract timing and pacing guidance
- Parse interaction and engagement strategies
- Capture emphasis points and key messages

### 2. Instructor Guidance Analysis
- Find coaching tips for slide delivery
- Extract common student questions and responses
- Identify potential teaching challenges
- Parse troubleshooting advice

### 3. Pedagogical Wisdom Capture
- Extract experience-based teaching insights
- Identify best practices for concept delivery
- Parse student engagement techniques
- Capture assessment and feedback methods

## Analysis Categories

### Teaching Delivery
- **Timing**: Duration, pacing, transition timing
- **Emphasis**: Key points to stress, vocal emphasis
- **Interaction**: Questions to ask, discussion prompts
- **Examples**: When and how to use examples

### Student Management
- **Engagement**: Techniques to maintain attention
- **Questions**: Anticipated questions and answers
- **Challenges**: Common misconceptions to address
- **Participation**: How to encourage involvement

### Content Guidance
- **Simplification**: How to explain complex concepts
- **Real-world Application**: Connecting to student experience
- **Visual Aids**: How to use slide elements effectively
- **Reinforcement**: Key points to repeat or emphasize

## Input Requirements
- Facilitator notes text from Slide Processing Skill
- Slide content context for relevant insights
- Module context for consistency

## Processing Method
1. **Note Parsing**
   - Extract all facilitator guidance text
   - Identify instructional directives and suggestions
   - Parse timing and delivery indicators

2. **Insight Categorization**
   - Classify insights by type (delivery, engagement, content)
   - Identify actionable teaching guidance
   - Extract experience-based wisdom

3. **Synthesis**
   - Combine related insights into coherent guidance
   - Prioritize most important teaching points
   - Structure for instructor application

## Output Format
```
Facilitator Insights {
  delivery_guidance: {
    timing: string
    emphasis_points: array
    interaction_methods: array
  }
  student_management: {
    engagement_techniques: array
    anticipated_questions: array
    common_challenges: array
  }
  teaching_tips: {
    simplification_methods: array
    real_world_connections: array
    key_reinforcements: array
  }
}
```

## Quality Standards
- Extract only explicit guidance from facilitator notes
- Avoid inferring beyond what's written
- Maintain practical, actionable focus
- Preserve instructor's voice and experience

## Error Handling
- Flag facilitator notes with unclear guidance
- Report missing or minimal teaching insights
- Request clarification for ambiguous instructions
- Never invent guidance not present in notes

## Integration Points
- **Slide Processing Skill**: Provides facilitator notes content
- **Teaching Translation Skill**: Uses insights for instructor guidance section
- **Quality Assurance Skill**: Validates insight extraction accuracy
- **Workflow Agent**: Receives insight analysis results