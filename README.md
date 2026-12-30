# OpenPDF

**Chat with your PDFs. Get answers with page-level citations.**

OpenPDF is a lightweight PDF question-answering application built with FastAPI. Upload one or more PDFs, ask questions across them, and jump to the cited pages. It uses keyword-based BM25 retrieval and an OpenAI-compatible LLM endpoint.

## Features

- Guest sessions using a browser-stored token.
- Upload, list, view, and delete PDF documents.
- Ask questions across multiple selected PDFs.
- BM25 passage retrieval with page metadata.
- Page-level citations and navigation to cited PDF pages.
- Text extraction with PyMuPDF.
- OCR support for scanned pages through the Tesseract/Docker setup (limited to the first 20 scanned pages).
- Automatic cleanup of expired documents after 24 hours.

## Tech stack

| Layer | Technology | Role |
| --- | --- | --- |
| Frontend | HTML, CSS, JavaScript | Browser interface, upload flow, document list, and chat |
| PDF viewer | PDF.js | Render PDF pages and navigate to cited pages |
| Browser storage | localStorage | Store the guest session token |
| Backend | Python, FastAPI, Uvicorn | Serve the UI and REST API |
| PDF processing | PyMuPDF | Extract PDF text and page information |
| OCR | Tesseract | Extract text from scanned pages when OCR is available |
| Retrieval | BM25 | Rank passages relevant to a question |
| LLM integration | OpenAI-compatible API (for example, Groq) or compatible Ollama endpoint | Generate answers from retrieved passages |
| Database | SQLite | Store documents and extracted text chunks |
| Deployment | Docker, Render | Package and deploy the service |

> **Implementation notes:** Retrieval is keyword-based (BM25), not embedding/vector-search based. OpenPDF currently uses guest-token sessions rather than registered accounts. Rate limits are in-memory and intended for a single running instance. The LLM provider depends on the endpoint configured by the deployer.

## Architecture

### System architecture

This diagram shows the browser UI communicating with the FastAPI service, which coordinates document processing, retrieval, SQLite storage, and LLM requests.

```mermaid
flowchart LR
  subgraph Browser
    UI["index.html<br/>UI and chat"]
    Viewer["PDF.js viewer"]
    Token[("localStorage<br/>guest token")]
    UI --> Viewer
    UI --> Token
  end

  subgraph Render["Render (Docker container)"]
    subgraph FastAPI["FastAPI (main.py)"]
      API((REST API))
      Guard["Session check<br/>and rate limits"]
      Docs["Document service<br/>upload, list, view, delete"]
      Chat["Chat service"]
      Rank["BM25 ranker"]
      API --> Guard
      Guard --> Docs
      Guard --> Chat
      Chat --> Rank
    end
    Mu["PyMuPDF"]
    OCR["Tesseract OCR"]
    DB[("SQLite (temporary)<br/>docs and chunks")]
    Docs --> Mu
    Mu --> OCR
    Docs --> DB
    Chat --> DB
  end

  LLM["LLM provider<br/>Groq or Ollama"]
  UI <-->|"HTTPS + X-Token"| API
  Chat -->|"question + passages"| LLM
```

### Use-case diagram

The main guest-user interactions and the external language-model dependency are shown below.

```mermaid
flowchart LR
  User["Guest user"]
  subgraph OpenPDF
    Upload(["Upload PDF"])
    Extract(["Validate and extract text"])
    OCR(["Run OCR"])
    List(["View document list"])
    Read(["Read PDF pages"])
    Ask(["Ask a question"])
    Retrieve(["Retrieve passages"])
    Jump(["Jump to cited page"])
    Delete(["Delete document"])
    NewChat(["Start new chat"])
    Upload -.->|"include"| Extract
    OCR -.->|"extend: scanned page"| Extract
    Ask -.->|"include"| Retrieve
    Jump -.->|"include"| Read
  end
  LLM["LLM provider<br/>Groq or Ollama"]
  User --> Upload
  User --> List
  User --> Read
  User --> Ask
  User --> Jump
  User --> Delete
  User --> NewChat
  Ask --> LLM
```

## Run locally

Clone the repository and install dependencies:

```bash
git clone https://github.com/aziraxariza/Openpdf.git
cd Openpdf
python -m venv .venv

# Windows PowerShell
.venv\\Scripts\\Activate.ps1

# macOS / Linux
# source .venv/bin/activate

pip install -r requirements.txt
```

Configure the LLM endpoint and API key using the variables documented in [`.env.example`](.env.example). Then start the server:

```bash
uvicorn main:app --reload
```

Open the local URL printed by Uvicorn. Interactive API documentation is available at `/docs`.

## API overview

All `/api` routes require an `X-Token` header containing the guest session token (32 hexadecimal characters).

| Endpoint | Purpose |
| --- | --- |
| `POST /api/docs` | Upload a PDF |
| `GET /api/docs` | List documents owned by the guest session |
| `GET /api/docs/{id}/file` | Retrieve a PDF for viewing |
| `DELETE /api/docs/{id}` | Delete a document |
| `POST /api/chat` | Ask a question using `{ids, question, history}` |

See the interactive API docs at `/docs` for request and response schemas.

## Deployment

The repository includes a `Dockerfile` and `render.yaml` for deployment. Configure the required LLM environment variables in your hosting provider's dashboard; never commit real credentials.

SQLite is used as temporary storage in the current setup. For production use, configure persistent storage and account for the single-instance assumptions of in-memory rate limiting.

## Known limitations

- No registered-user accounts; sessions are guest-token based.
- Retrieval uses BM25 keyword ranking rather than semantic vector search.
- In-memory rate limits are not shared across multiple server instances.
- OCR depends on the Docker/Tesseract setup and is limited to the first 20 scanned pages.
- Citations identify retrieved source pages; verify that the cited passage supports the generated claim.

## Contributing

Issues and pull requests are welcome. See [`CONTRIBUTING.md`](CONTRIBUTING.md).

## License

OpenPDF is distributed under the MIT License. See [`LICENSE`](LICENSE).
