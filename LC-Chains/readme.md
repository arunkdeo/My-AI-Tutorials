# LangChain Chains

This folder contains examples of common LangChain chain patterns. Each program
can be run independently from the project root.

## Programs

### Sequential chain

[sequential_chain.py](sequential_chain.py) runs multiple steps in order:

1. Generate detailed content about a topic with an Ollama model.
2. Parse the generated content as text.
3. Summarize the content in five lines with the Ollama model.
4. Parse the final summary as text.

Diagram: [sequential_chain.md](sequential_chain.md)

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

```text
python chains/sequential_chain.py
```

### Parallel chain

[parallel_chain.py](parallel_chain.py) processes the same topic through two
branches at the same time:

- The Gemini branch generates scientific notes.
- The Ollama branch generates quiz questions.
- An Ollama merge step combines the notes and quiz into one document.

Diagram: [parallel_chain.md](parallel_chain.md)

```mermaid
flowchart LR
	topic[Topic input]

	topic --> notesPrompt[Notes prompt]
	topic --> quizPrompt[Quiz prompt]

	notesPrompt --> gemini[Gemini model]
	gemini --> notesParser[Notes string parser]
	notesParser --> notes[notes]

	quizPrompt --> ollamaQuiz[Ollama model]
	ollamaQuiz --> quizParser[Quiz string parser]
	quizParser --> quiz[quiz]

	notes --> merge[Merge notes and quiz]
	quiz --> merge
	merge --> ollamaMerge[Ollama model]
	ollamaMerge --> finalParser[Final string parser]
	finalParser --> result[Final response]
```

```text
python chains/parallel_chain.py
```

### Conditional chain

[conditional_chain.py](conditional_chain.py) classifies feedback as positive or
negative, then uses a conditional branch to generate the appropriate reply. If
the sentiment does not match either supported value, the chain returns a
fallback message.

Diagram: [conditional_chain.md](conditional_chain.md)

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

```text
python chains/conditional_chain.py
```

## Requirements

Install the project dependencies before running the examples:

```text
pip install -r requirements.txt
```

The examples use Ollama locally and the Google Gemini API. Make sure the
required Ollama model is available and configure the Gemini credentials expected
by `ChatGoogleGenerativeAI` in the project's environment before running the
Gemini-based examples.
