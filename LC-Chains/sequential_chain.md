# Sequential Chain

```mermaid
flowchart LR
    topic[Topic input] --> topicPrompt[Detailed topic prompt]
    topicPrompt --> firstModel[Ollama model]
    firstModel --> firstParser[Text output parser]
    firstParser --> detailedText[Detailed topic text]

    detailedText --> summaryPrompt[Five-line summary prompt]
    summaryPrompt --> secondModel[Ollama model]
    secondModel --> secondParser[Text output parser]
    secondParser --> response[Final summary response]
```
