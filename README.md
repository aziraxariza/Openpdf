# OpenPDF
Chat with PDFs, with page citations. FastAPI + PyMuPDF + BM25 retrieval + any OpenAI-compatible LLM.

## Features
Guest sessions, multi-PDF questions, clickable page citations, OCR (first 20 scanned pages, Docker only), 24 h cleanup.

## Run locally
Fork, then:

    git clone https://github.com/aziraxariza/Openpdf && cd Openpdf
    pip install -r requirements.txt
    export LLM_API_KEY=your_key   # see .env.example
    uvicorn main:app --reload

## Architecture and API
One service serves the UI and API. All /api routes need an `X-Token` header (32 hex characters).
`POST /api/docs` upload, `GET /api/docs` list, `GET /api/docs/{id}/file`, `DELETE /api/docs/{id}`, `POST /api/chat` with `{ids, question, history}`. Interactive docs at /docs.

## Limits
No accounts yet. Retrieval is keyword based. Rate limits are in memory (run one instance). Citations point to the retrieved page, but check that it supports the claim.
