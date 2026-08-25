# Conditional Chain

```mermaid
flowchart TD
    feedback[Feedback input] --> sentimentPrompt[Sentiment classification prompt]
    sentimentPrompt --> model[Gemini model]
    model --> sentimentParser[Pydantic sentiment parser]
    sentimentParser --> branch{Sentiment?}

    branch -->|Positive| positivePrompt[Positive response prompt]
    positivePrompt --> positiveModel[Gemini model]
    positiveModel --> positiveParser[String parser]
    positiveParser --> response[Final response]

    branch -->|Negative| negativePrompt[Negative response prompt]
    negativePrompt --> negativeModel[Gemini model]
    negativeModel --> negativeParser[String parser]
    negativeParser --> response

    branch -->|Other or unmatched| fallback[Default fallback message]
    fallback --> response
```
