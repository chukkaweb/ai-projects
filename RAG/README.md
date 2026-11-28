# RAG – Retrieval-Augmented Generation

## Overview

This folder contains my learning, experiments, implementations, and projects related to **Retrieval-Augmented Generation (RAG)** and AI-powered knowledge retrieval systems.

The objective is to understand how RAG works and how to build practical AI applications that retrieve relevant information from external knowledge sources and use it to generate accurate, context-aware responses.

All RAG-related projects, POCs, experiments, and implementations will be maintained under this folder.

## Learning Objectives

- Understand RAG architecture and its working principles.
- Learn how to connect LLMs with external knowledge sources.
- Understand document ingestion and processing.
- Learn text chunking and embedding generation.
- Explore vector databases and similarity search.
- Implement semantic search and retrieval pipelines.
- Understand prompt engineering for RAG applications.
- Learn context injection and response generation.
- Implement source references and citations.
- Evaluate RAG response quality and retrieval accuracy.
- Explore advanced RAG architectures and agentic RAG.

## RAG Architecture
Typical RAG workflow:

```text
                DOCUMENT INGESTION
                        |
                        v
                 Load Documents
                        |
                        v
                 Document Processing
                        |
                        v
                     Chunking
                        |
                        v
                Embedding Generation
                        |
                        v
                 Vector Database
                        |
                        |
                  USER QUERY
                        |
                        v
                Query Embedding
                        |
                        v
                  Retrieval
                        |
                        v
               Relevant Documents
                        |
                        v
                 Context Injection
                        |
                        v
                  LLM Generation
                        |
                        v
                  Final Response
                        |
                        v
                Sources / Citations
```
---

**Purpose of this repository:** Learn, experiment, build, document, and progressively develop practical RAG-based AI applications.
