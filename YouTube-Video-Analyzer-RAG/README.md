# YouTube Video Analyzer RAG

A Streamlit application for asking questions about a YouTube video. The app retrieves the video's English transcript, converts it into searchable vector representations, and uses Google Gemini to answer questions using only the retrieved transcript context.

## How It Works

```mermaid
flowchart TD
	user[User] --> ui[Streamlit UI\n`src/ui.py`]
	ui --> validate{Video ID and\nquestion valid?}
	validate -- No --> ui
	validate -- Yes --> main[Answer pipeline\n`src/main.py`]

	main --> retriever[Build retriever\n`vectore_store_retriever`]
	retriever --> youtube[YouTube Transcript API]
	youtube --> transcript[English transcript]
	transcript --> splitter[Recursive character splitter\nchunk 1000 / overlap 200]
	splitter --> embeddings[Google Generative AI embeddings\n`gemini-embedding-2`]
	embeddings --> faiss[In-memory FAISS index]
	faiss --> mmr[MMR retriever\nk=3, fetch_k=20]

	user --> question[Question]
	question --> parallel[RunnableParallel]
	mmr --> parallel
	parallel --> prompt[Grounded prompt\ncontext + question]
	prompt --> model[Google Gemini\n`gemini-3.7-flash`]
	model --> parser[String output parser]
	parser --> result[Analysis result]
	result --> ui
```

For each submitted question, the current implementation fetches the transcript and rebuilds the FAISS index before retrieval. The index is not persisted between requests.

## Project Structure

```text
src/
├── ui.py                    # Streamlit interface and session state
├── main.py                  # Retrieval and generation chain
├── youtube/
│   └── transcripts.py       # English transcript retrieval
└── store/
	└── faiss_store.py       # Chunking, embeddings, FAISS, and retriever
```

## Requirements

- Python 3.10+
- A Google Generative AI API key
- A YouTube video with an available English transcript

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file in the project root:

```env
GOOGLE_API_KEY=your_google_api_key
```

## Run the App

From the project root, start Streamlit with `src` on the Python path:

```bash
streamlit run src/ui.py
```

Then enter a YouTube video ID and a question, such as `Can you summarize the video?`.

## Response Behavior

The prompt instructs Gemini to answer only from the retrieved transcript chunks. When the retrieved context is insufficient, the model is instructed to say that it does not know. Transcript failures, including disabled transcripts, are shown in the analysis output as processing errors.
