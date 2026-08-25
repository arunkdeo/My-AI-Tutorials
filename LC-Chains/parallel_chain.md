# Parallel Chain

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
