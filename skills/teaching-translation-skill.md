# Teaching Translation Skill

## Purpose
Converts technical HP content into plain language explanations suitable for grade 8 reading level, incorporating facilitator insights and real-life examples.

## Responsibilities

### 1. Plain Language Translation
- Simplify complex HP concepts to grade 8 level
- Replace technical terminology with everyday language
- Ensure accessibility for non-academic audiences
- Maintain concept accuracy while improving clarity

### 2. Real-Life Example Generation
- Create relatable examples from family, driving, home situations
- Connect abstract concepts to everyday experiences
- Use non-work scenarios to enhance understanding
- Provide memorable analogies and comparisons

### 3. Instructor Guidance Creation
- Synthesize facilitator insights into actionable guidance
- Provide specific delivery recommendations
- Include timing and emphasis suggestions
- Offer troubleshooting advice for common challenges

### 4. Complete Explanation Assembly
- Combine all elements into coherent slide explanation
- Structure content for instructor understanding and confidence
- Ensure logical flow from concept to application

## Translation Principles

### Grade 8 Language Standards
- **Vocabulary**: Use everyday words, avoid jargon
- **Sentence Length**: Keep sentences clear and concise
- **Complexity**: Break complex ideas into simple steps
- **Examples**: Use familiar, relatable scenarios

### Content Fidelity
- **Accuracy**: Never change core HP concepts
- **Completeness**: Include all essential information
- **Context**: Maintain concept relationships
- **Authority**: Base all explanations on HP Knowledge Skill content

## Processing Method

### 1. Content Analysis
- Receive slide content and facilitator notes
- Validate concepts with HP Knowledge Skill
- Identify key learning objectives
- Assess complexity level

### 2. Language Simplification
- Replace technical terms with plain language
- Break complex sentences into simpler ones
- Use active voice and direct statements
- Eliminate unnecessary complexity

### 3. Example Generation
- Identify concepts needing real-life examples
- Create family/home/driving scenarios
- Ensure examples clearly illustrate the concept
- Keep examples brief and memorable

### 4. Instructor Guidance Integration
- Apply facilitator insights to delivery guidance
- Include timing and emphasis recommendations
- Provide specific teaching suggestions
- Address potential student questions

## Input Requirements
- Slide content from Slide Processing Skill
- Facilitator insights from Facilitator Insight Skill
- HP concept validation from Knowledge Validation Skill
- Real-world context for example generation

## Output Structure
```
Slide Explanation {
  slide_number: integer
  concept_taught: string
  plain_explanation: string
  facilitator_insights: string
  delivery_guidance: string
  real_life_example: string (optional)
  watch_out_for: string
}
```

## Example Translation Process
**Technical**: "Human Performance factors that influence decision-making include cognitive load, situational awareness, and risk perception."

**Plain Language**: "When people make decisions, three main things affect their thinking: how much they're trying to think about at once, how well they understand what's happening around them, and how dangerous they think the situation is."

**Real-Life Example**: "Think about driving in heavy rain. If you're also talking on the phone (high cognitive load), can't see clearly through your windshield (poor situational awareness), and don't realize how slippery the road is (poor risk perception), you're more likely to make a bad driving decision."

## Quality Standards
- All explanations must pass grade 8 readability
- Examples must be genuinely relatable and clear
- Instructor guidance must be specific and actionable
- Never compromise HP concept accuracy for simplicity

## Error Handling
- Flag concepts that cannot be simplified appropriately
- Request additional examples when initial ones are unclear
- Alert when facilitator insights are insufficient
- Never guess or invent information not in source materials

## Integration Points
- **HP Knowledge Skill**: Provides authoritative concept definitions
- **Facilitator Insight Skill**: Supplies teaching wisdom
- **Knowledge Validation Skill**: Confirms concept accuracy
- **Quality Assurance Skill**: Validates translation quality