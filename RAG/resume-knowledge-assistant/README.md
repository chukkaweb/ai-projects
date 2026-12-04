
# Resume Knowledge Assistant

An AI-powered document knowledge assistant that allows users to upload resumes, project documents, technical notes, and job descriptions. Users can ask questions and receive context-aware answers based on their uploaded documents.

## Project Objective

Build a full-stack AI application using React, TypeScript, Node.js, MongoDB, LLM APIs, and Retrieval-Augmented Generation (RAG).

The application will:
- Upload and manage documents.
- Extract text from PDF and text files.
- Split documents into smaller chunks.
- Generate embeddings for document chunks.
- Store embeddings in MongoDB Atlas Vector Search.
- Retrieve relevant information based on user questions.
- Generate answers using an LLM.
- Display answers with references to their source documents.

## Key Features

1. Document Upload and Management
2. PDF Text Extraction
3. Document Chunking
4. Text Embeddings
5. Vector Database Storage
6. Semantic Search
7. Retrieval-Augmented Generation (RAG)
8. AI-powered Question Answering
9. Source References and Citations
10. Chat Interface

## Technology Stack

### Frontend
- React
- TypeScript
- Vite
- HTML5
- SCSS

### Backend
- Node.js
- Express.js
- TypeScript
- REST APIs

### AI and RAG
- Claude API
- Embedding Models
- Retrieval-Augmented Generation
- LangChain.js (future phase)

### Database
- MongoDB Atlas
- MongoDB Atlas Vector Search

### DevOps
- Git and GitHub
- Docker
- AWS / Azure

## Application Architecture

User
  |
  v
React + TypeScript
  |
  v
Node.js + Express API
  |
  v
Document Processing
  |
  +--> PDF Text Extraction
  |
  +--> Document Chunking
  |
  +--> Embedding Generation
  |
  v
MongoDB Atlas Vector Search
  |
  v
User Question
  |
  v
Semantic Retrieval
  |
  v
Relevant Document Context
  |
  v
Claude LLM API
  |
  v
Generated Answer
  |
  v
React Chat Interface

## Development Roadmap

### Phase 1: Project Setup
- Initialize React application.
- Initialize Node.js backend.
- Configure TypeScript.
- Create frontend and backend structure.
- Configure environment variables.

### Phase 2: LLM Integration
- Understand LLM APIs.
- Integrate Claude API.
- Implement prompt handling.
- Generate AI responses.

### Phase 3: Document Processing
- Implement document upload.
- Extract PDF text.
- Implement document chunking.
- Store processed documents.

### Phase 4: Embeddings and Vector Search
- Understand embeddings.
- Generate embeddings.
- Configure MongoDB Atlas Vector Search.
- Store and retrieve vectors.

### Phase 5: RAG Implementation
- Implement semantic search.
- Retrieve relevant document chunks.
- Pass retrieved context to Claude.
- Generate context-aware answers.

### Phase 6: Frontend Integration
- Build document management UI.
- Build chat interface.
- Display answers and source references.

### Phase 7: Advanced AI Capabilities
- Integrate LangChain.js.
- Implement metadata filtering.
- Improve retrieval accuracy.
- Explore MCP and tool calling.
- Explore Agentic AI workflows.

### Phase 8: Deployment
- Dockerize the application.
- Configure production environment.
- Deploy frontend and backend.
- Configure monitoring and logging.

## Learning Objectives

By completing this project, gain practical experience in:

- Full-stack application development.
- LLM API integration.
- Prompt engineering.
- Embeddings and vector databases.
- Semantic search.
- RAG architecture.
- AI application development.
- MCP and Agentic AI fundamentals.
- Production deployment.

## Development Approach

Implement one phase at a time. Test each feature before proceeding to the next phase. Maintain documentation and record important technical decisions.
