# AETHER — Autonomous Customer Support Intelligence

> **Beyond Answers. Into Action.**
>
> An AI-powered autonomous customer support agent that understands customer queries, retrieves knowledge, interacts with backend systems, executes workflows, and safely handles sensitive operations through human approval.

---

## Table of Contents

- [Overview](#overview)
- [Problem Statement](#problem-statement)
- [Project Objectives](#project-objectives)
- [Key Features](#key-features)
- [System Architecture](#system-architecture)
- [Technology Stack](#technology-stack)
- [How AETHER Works](#how-aether-works)
- [AI Agent Workflow](#ai-agent-workflow)
- [RAG Pipeline](#rag-pipeline)
- [Agent Tools](#agent-tools)
- [Human-in-the-Loop](#human-in-the-loop)
- [Conversation Memory](#conversation-memory)
- [MCP Integration](#mcp-integration)
- [Database Architecture](#database-architecture)
- [Open-Source Datasets](#open-source-datasets)
- [Synthetic Data Generation](#synthetic-data-generation)
- [Project Structure](#project-structure)
- [Prerequisites](#prerequisites)
- [Installation and Setup](#installation-and-setup)
- [Environment Variables](#environment-variables)
- [Running the Project](#running-the-project)
- [API Documentation](#api-documentation)
- [Example Use Cases](#example-use-cases)
- [Security and Guardrails](#security-and-guardrails)
- [Testing and Evaluation](#testing-and-evaluation)
- [Observability](#observability)
- [Deployment](#deployment)
- [Development Roadmap](#development-roadmap)
- [Future Enhancements](#future-enhancements)
- [Contributing](#contributing)
- [License](#license)

---

# Overview

AETHER is an autonomous AI customer support platform designed to go beyond traditional chatbot functionality.

Traditional chatbots primarily respond to customer queries using predefined responses or knowledge base articles. AETHER combines Large Language Models (LLMs), Retrieval-Augmented Generation (RAG), agent orchestration, backend tools, persistent memory, and human approval workflows to resolve customer issues and perform real-world actions.

The agent can understand customer intent, retrieve relevant information, check order status, create support tickets, validate refund requests, initiate approval workflows, and escalate complex issues to human support agents.

AETHER is designed around the principle:

> **An AI support agent should not only understand a problem. It should be capable of safely solving it.**

## Product Vision

Build an intelligent customer support system capable of handling routine customer interactions autonomously while ensuring sensitive, uncertain, or high-risk operations remain controlled and auditable.

---

# Problem Statement

Traditional customer support systems face several challenges:

- Repetitive customer queries
- High support ticket volume
- Slow response times
- Manual order-status verification
- Repetitive refund and return processing
- Lack of context across conversations
- Difficulty connecting AI assistants with backend systems
- Limited automation of support workflows
- Inconsistent responses across support agents
- Difficulty identifying issues requiring human intervention

AETHER addresses these challenges by combining conversational AI with backend automation and workflow orchestration.

---

# Project Objectives

The primary objectives of AETHER are:

1. Build an AI-powered customer support agent using LLMs.
2. Implement Retrieval-Augmented Generation for knowledge-based answers.
3. Integrate transactional backend APIs through agent tools.
4. Enable order tracking and customer account-related workflows.
5. Automate support ticket creation.
6. Implement return and refund eligibility validation.
7. Introduce human approval for sensitive operations.
8. Maintain persistent conversation memory.
9. Implement workflow orchestration using LangGraph.
10. Integrate external tools using Model Context Protocol (MCP).
11. Implement secure and auditable AI tool execution.
12. Evaluate AI response quality, retrieval quality, and action accuracy.

---

# Key Features

## 1. Intelligent Customer Query Understanding

AETHER uses LLM-based intent recognition to understand customer queries and identify the appropriate workflow.

Supported intents include:

- General FAQ
- Product inquiry
- Order tracking
- Delivery delay
- Order cancellation
- Return request
- Refund request
- Payment issue
- Damaged product
- Wrong item received
- Account issue
- Complaint
- Human support request

## 2. Retrieval-Augmented Generation (RAG)

The agent retrieves relevant information from a curated knowledge base before generating answers.

Knowledge sources may include:

- Return policies
- Refund policies
- Shipping policies
- Cancellation policies
- Warranty documentation
- Product FAQs
- Support SOPs
- Product documentation

## 3. Order Tracking

Customers can request order information.

The agent can retrieve:

- Order number
- Order status
- Payment status
- Shipment status
- Tracking information
- Estimated delivery date
- Ordered products

## 4. Support Ticket Management

The agent can create support tickets for:

- Delivery problems
- Damaged products
- Wrong items
- Payment failures
- Missing products
- Technical problems
- Customer complaints

Tickets can include:

- Ticket ID
- Customer ID
- Order reference
- Category
- Priority
- Description
- Status
- Conversation reference

## 5. Refund Management

AETHER supports refund workflows involving:

- Refund eligibility validation
- Payment verification
- Order validation
- Refund amount calculation
- Duplicate refund prevention
- Approval requirements
- Refund status tracking
- Audit logging

Refunds are executed only through validated backend workflows.

## 6. Human Escalation

The agent can escalate issues when:

- The customer explicitly requests a human
- The issue is complex
- The agent cannot resolve the issue
- The knowledge base lacks sufficient information
- A sensitive operation requires authorization
- The customer expresses severe dissatisfaction
- A tool or external service repeatedly fails

## 7. Conversation Memory

AETHER maintains conversation context using persistent state.

Memory includes:

- Recent messages
- Conversation summaries
- Customer preferences
- Open support tickets
- Pending refund requests
- Previous actions
- Workflow state

## 8. Tool Calling

The agent can interact with backend services through controlled tools.

Example tools:

- `get_order_status`
- `get_customer_orders`
- `check_refund_eligibility`
- `create_return_request`
- `create_support_ticket`
- `get_ticket_status`
- `request_refund_approval`
- `escalate_to_human`

## 9. Workflow Orchestration

LangGraph manages agent state, routing, workflow execution, approval gates, error handling, and persistence.

## 10. MCP Integration

AETHER supports Model Context Protocol for standardized integration with external tools and services.

---

# System Architecture

```mermaid
flowchart TD
    CUSTOMER[Customer] --> FRONTEND[Next.js Frontend]
    FRONTEND --> API[FastAPI Backend]

    API --> AUTH[Authentication and Authorization]
    AUTH --> AGENT[LangGraph Agent]

    AGENT --> ROUTER[Intent Router]

    ROUTER --> RAG[RAG Knowledge Retrieval]
    ROUTER --> ORDER[Order Tools]
    ROUTER --> TICKET[Ticket Tools]
    ROUTER --> REFUND[Refund Workflow]
    ROUTER --> HUMAN[Human Escalation]

    RAG --> VECTOR[(PostgreSQL + pgvector)]

    ORDER --> DATABASE[(PostgreSQL)]
    TICKET --> DATABASE
    REFUND --> DATABASE

    REFUND --> APPROVAL[Human Approval]
    APPROVAL --> REFUND_EXEC[Refund Execution]

    AGENT --> MEMORY[Conversation Memory]
    MEMORY --> REDIS[(Redis)]
    MEMORY --> DATABASE

    AGENT --> MCP[MCP Client]
    MCP --> MCP_SERVER[MCP Servers]

    API --> OBS[Observability]
```

## Architecture Components

| Component        | Responsibility                                                  |
| ---------------- | --------------------------------------------------------------- |
| Next.js frontend | Customer chat and support dashboard                             |
| FastAPI backend  | API gateway and backend orchestration                           |
| LangGraph        | Agent workflows and state management                            |
| LLM              | Language understanding, structured outputs, response generation |
| RAG pipeline     | Knowledge retrieval and grounding                               |
| PostgreSQL       | Transactional data and persistent records                       |
| pgvector         | Vector similarity search                                        |
| Redis            | Cache, temporary state, and supporting infrastructure           |
| MCP              | External tool integration                                       |
| Human approval   | Authorization for sensitive workflows                           |
| Observability    | Logs, traces, metrics, and AI workflow inspection               |

---

# Technology Stack

## Backend

- Python
- FastAPI
- Pydantic
- SQLAlchemy
- Alembic
- REST APIs

## AI and Agent Framework

- LangGraph
- LangChain
- LLM APIs
- Structured Outputs
- Function / Tool Calling

## Retrieval-Augmented Generation

- Sentence Transformers
- BGE Embeddings
- PostgreSQL
- pgvector
- Hybrid Retrieval
- Optional Reranking

## Database

- PostgreSQL
- pgvector

## Cache and State

- Redis

## Frontend

- Next.js
- React
- TypeScript
- Tailwind CSS
- Shadcn UI
- TanStack Query

## MCP

- Model Context Protocol
- MCP Python SDK
- LangChain MCP Adapters

## Testing

- Pytest
- Pytest Asyncio
- HTTPX
- Integration Tests
- AI Evaluation

## DevOps

- Docker
- Docker Compose
- GitHub Actions
- CI/CD

## Observability

- LangSmith
- OpenTelemetry
- Prometheus
- Grafana
- Structured Logging

---

# How AETHER Works

When a customer sends a message, the following process occurs:

1. The frontend sends the customer message to FastAPI.
2. The API authenticates the user.
3. The backend loads customer and conversation context.
4. The message is passed to the LangGraph agent.
5. The agent identifies customer intent.
6. The workflow router selects the appropriate path.
7. The agent retrieves relevant documents or invokes backend tools.
8. The business service validates the requested operation.
9. Sensitive operations are paused for approval when necessary.
10. The approved operation is executed.
11. The result is stored in PostgreSQL.
12. Conversation state and memory are updated.
13. The agent generates a response.
14. The response is returned to the frontend.

---

# AI Agent Workflow

```mermaid
flowchart TD
    START[Customer Message] --> MEMORY[Load Conversation Memory]
    MEMORY --> CLASSIFY[Intent Classification]

    CLASSIFY --> ROUTE{Intent Routing}

    ROUTE -->|FAQ| RAG[Knowledge Retrieval]
    ROUTE -->|Order Status| ORDER[Order Lookup]
    ROUTE -->|Refund| REFUND[Refund Workflow]
    ROUTE -->|Return| RETURN[Return Workflow]
    ROUTE -->|Support Issue| TICKET[Create Ticket]
    ROUTE -->|Complex Issue| ESCALATE[Human Escalation]

    RAG --> RESPONSE[Response Generation]
    ORDER --> RESPONSE
    RETURN --> RESPONSE
    TICKET --> RESPONSE
    ESCALATE --> RESPONSE

    REFUND --> ELIGIBILITY[Eligibility Validation]
    ELIGIBILITY --> APPROVAL{Approval Required?}

    APPROVAL -->|No| EXECUTE[Execute Refund]
    APPROVAL -->|Yes| HUMAN[Human Approval]

    HUMAN --> EXECUTE

    EXECUTE --> RESPONSE

    RESPONSE --> SAVE[Persist Conversation]
    SAVE --> END[Return Response]
```

## Intent Categories

| Intent               | Workflow                                        |
| -------------------- | ----------------------------------------------- |
| `greeting`           | Welcome response                                |
| `faq`                | RAG retrieval                                   |
| `product_question`   | Product knowledge retrieval                     |
| `order_status`       | Order lookup tool                               |
| `delivery_delay`     | Shipment lookup and ticket creation if required |
| `order_cancellation` | Cancellation eligibility workflow               |
| `return_request`     | Return validation                               |
| `refund_request`     | Refund workflow                                 |
| `payment_issue`      | Payment lookup and support workflow             |
| `damaged_product`    | Return or ticket workflow                       |
| `wrong_item`         | Ticket or return workflow                       |
| `account_issue`      | Account support workflow                        |
| `complaint`          | Complaint handling and escalation               |
| `human_handoff`      | Human escalation                                |
| `unknown`            | Clarification or fallback                       |

---

# RAG Pipeline

AETHER uses RAG to provide grounded responses based on approved business knowledge.

## Knowledge Sources

- Markdown policy files
- FAQ documents
- Product documentation
- PDF documents
- Support SOPs
- Approved operational documentation

## RAG Architecture

```mermaid
flowchart TD
    A[Knowledge Sources] --> B[Document Loader]
    B --> C[Document Cleaning]
    C --> D[Chunking]
    D --> E[Embedding Generation]
    E --> F[(PostgreSQL + pgvector)]

    Q[Customer Question] --> QE[Query Embedding]
    QE --> R[Retriever]
    F --> R

    R --> RR[Relevant Chunks]
    RR --> LLM[LLM]
    LLM --> RESPONSE[Grounded Response]
```

## Initial RAG Configuration

| Parameter           | Initial Configuration       |
| ------------------- | --------------------------- |
| Chunk size          | 500–800 tokens              |
| Chunk overlap       | 100 tokens                  |
| Embedding model     | `BAAI/bge-small-en-v1.5`    |
| Embedding dimension | 384                         |
| Retrieval top-k     | 4–6                         |
| Vector store        | PostgreSQL + pgvector       |
| Distance metric     | Cosine similarity           |
| Search              | Vector + keyword/hybrid     |
| Reranking           | Optional future enhancement |

These are initial values. Retrieval parameters should be tuned through evaluation.

## Knowledge Base Documents

```text
knowledge/
├── return_policy.md
├── refund_policy.md
├── shipping_policy.md
├── cancellation_policy.md
├── warranty_policy.md
├── payment_policy.md
├── account_security.md
├── escalation_policy.md
└── faq.md
```

## Example Knowledge Document

### Return Policy

```markdown
# Return Policy

Customers may request returns within 30 days of delivery.

Products must be unused and returned with original packaging.

Damaged or incorrect products may qualify for policy exceptions.

Return requests must be associated with a valid order.

Refunds are not automatically approved solely because
a customer requests one.

Refunds are processed after eligibility verification
and the required approval process.
```

## Embedding Model

Initial embedding model:

`BAAI/bge-small-en-v1.5`

Model reference:

[https://huggingface.co/BAAI/bge-small-en-v1.5](https://huggingface.co/BAAI/bge-small-en-v1.5)

---

# Agent Tools

AETHER exposes backend operations through controlled tools.

## Order Tools

### `get_order_status`

Retrieve the status of an authenticated customer's order.

Returns:

- Order number
- Order status
- Shipment status
- Estimated delivery
- Tracking information

### `get_customer_orders`

Retrieve the authenticated customer's order history.

## Ticket Tools

### `create_support_ticket`

Create a support ticket.

Input:

- Category
- Description
- Priority
- Optional order reference

### `get_ticket_status`

Retrieve ticket status and recent updates.

## Return Tools

### `create_return_request`

Create a return request after validating:

- Order ownership
- Delivery status
- Return eligibility
- Return window
- Product conditions
- Existing return requests

## Refund Tools

### `check_refund_eligibility`

Validate whether an order is eligible for refund consideration.

### `request_refund_approval`

Create a refund request and approval workflow.

### `execute_approved_refund`

Execute a refund only after required authorization has been verified.

## Escalation Tools

### `escalate_to_human`

Create an escalation record and route the issue to a human support queue.

---

# Human-in-the-Loop

Sensitive operations require human approval.

## Refund Workflow

```mermaid
flowchart TD
    A[Refund Request] --> B[Validate Customer]
    B --> C[Validate Order Ownership]
    C --> D[Validate Payment]
    D --> E[Calculate Refund Amount]
    E --> F[Check Eligibility]
    F --> G{Approval Required?}

    G -->|No| H[Execute Approved Workflow]
    G -->|Yes| I[Create Approval Request]

    I --> J[Human Review]
    J -->|Approve| H
    J -->|Reject| K[Record Rejection]

    H --> L[Record Transaction]
    L --> M[Notify Customer]
```

## Example Approval Rules

These are demonstration rules and can be configured for the project.

| Condition                                  | Workflow                            |
| ------------------------------------------ | ----------------------------------- |
| Eligible refund below configured threshold | Automated workflow if authorized    |
| Refund above threshold                     | Human approval                      |
| Duplicate refund                           | Reject                              |
| Order ownership mismatch                   | Reject                              |
| Invalid payment                            | Reject or escalate                  |
| Suspicious request                         | Escalate                            |
| Refund outside policy                      | Human review if exception permitted |

## Approval Requirements

- Refund amount calculated by backend
- Approval performed by authenticated staff
- AI cannot approve its own restricted request
- Approval records contain approver identity
- Refund execution is idempotent
- Refund state changes are audited
- Rejected requests cannot execute
- Approval must be associated with the exact refund request

---

# Conversation Memory

AETHER supports persistent conversational context.

## Memory Types

### Short-Term Memory

Contains recent conversation messages and current workflow state.

### Long-Term Memory

Contains useful customer preferences and recurring context.

### Structured Memory

Contains:

- Open tickets
- Pending refunds
- Recent orders
- Previous support resolutions
- Customer preferences
- Workflow state

## Memory Storage

| Data                  | Storage                  |
| --------------------- | ------------------------ |
| Conversation messages | PostgreSQL               |
| Graph checkpoints     | PostgreSQL checkpointing |
| Cache                 | Redis                    |
| Customer preferences  | PostgreSQL               |
| Semantic memory       | PostgreSQL + pgvector    |

Memory must be scoped to the authenticated customer and conversation.

---

# MCP Integration

AETHER uses Model Context Protocol to expose or consume external tools.

## MCP Architecture

```mermaid
flowchart TD
    AGENT[LangGraph Agent] --> CLIENT[MCP Client]
    CLIENT --> SERVER[ShopAssist MCP Server]

    SERVER --> ORDER[Order Service]
    SERVER --> TICKET[Ticket Service]
    SERVER --> REFUND[Refund Service]
    SERVER --> CUSTOMER[Customer Service]

    ORDER --> DB[(PostgreSQL)]
    TICKET --> DB
    REFUND --> DB
    CUSTOMER --> DB
```

## MCP Tools

```text
ShopAssist MCP Server

├── get_order_status
├── get_customer_orders
├── get_ticket_status
├── create_support_ticket
├── check_refund_eligibility
├── create_return_request
├── request_refund_approval
└── escalate_to_human
```

## Future MCP Integrations

- CRM
- Shopify
- Shipping providers
- Email
- Inventory management
- Payment provider sandbox
- External customer support systems

MCP tools must be authenticated, permission-controlled, and allowlisted. MCP does not replace authorization or business validation.

---

# Database Architecture

AETHER uses PostgreSQL as its primary transactional database.

## Database Tables

| Table                 | Description                  |
| --------------------- | ---------------------------- |
| `customers`           | Customer information         |
| `products`            | Product catalog              |
| `orders`              | Order information            |
| `order_items`         | Items associated with orders |
| `payments`            | Payment records              |
| `shipments`           | Shipping information         |
| `returns`             | Return requests              |
| `refunds`             | Refund records               |
| `support_tickets`     | Customer tickets             |
| `ticket_messages`     | Ticket messages              |
| `conversations`       | Conversation metadata        |
| `messages`            | Chat messages                |
| `agent_runs`          | Agent execution records      |
| `approval_requests`   | Human approvals              |
| `knowledge_documents` | Knowledge source metadata    |
| `knowledge_chunks`    | RAG content and vectors      |
| `audit_logs`          | Sensitive operation records  |

## Database Relationships

```mermaid
erDiagram
    CUSTOMERS ||--o{ ORDERS : places
    ORDERS ||--o{ ORDER_ITEMS : contains
    ORDERS ||--o{ PAYMENTS : has
    ORDERS ||--o{ SHIPMENTS : has
    ORDERS ||--o{ RETURNS : has
    RETURNS ||--o{ REFUNDS : generates
    CUSTOMERS ||--o{ SUPPORT_TICKETS : creates
    SUPPORT_TICKETS ||--o{ TICKET_MESSAGES : contains
    CUSTOMERS ||--o{ CONVERSATIONS : owns
    CONVERSATIONS ||--o{ MESSAGES : contains
    CONVERSATIONS ||--o{ AGENT_RUNS : generates
    AGENT_RUNS ||--o{ APPROVAL_REQUESTS : creates
```

---

# Open-Source Datasets

AETHER uses open datasets for conversational testing, intent analysis, evaluation, and benchmarking.

Transactional customer, order, payment, and refund data are generated synthetically to avoid using real customer information.

## 1. Ecom Chatbot Fine-tuning Dataset

Dataset:

[https://huggingface.co/datasets/rescommons/Ecom-Chatbot-Finetuning-Dataset](https://huggingface.co/datasets/rescommons/Ecom-Chatbot-Finetuning-Dataset)

Potential usage:

- Customer support conversations
- Intent examples
- Order management scenarios
- Refund scenarios
- Tool-calling examples
- RAG scenarios
- Escalation testing

## 2. Full Ecom Chatbot Dataset

Dataset:

[https://huggingface.co/datasets/rescommons/Full-Ecom-Chatbot-Dataset](https://huggingface.co/datasets/rescommons/Full-Ecom-Chatbot-Dataset)

Potential usage:

- Conversation evaluation
- Tool-call testing
- Support scenario benchmarks
- Customer interaction testing

## 3. Consumer Electronics Support Dataset

Dataset:

[https://huggingface.co/datasets/arpieb/consumer-electronics-support](https://huggingface.co/datasets/arpieb/consumer-electronics-support)

Potential usage:

- Technical support conversations
- Product-related issues
- Customer complaints
- Delivery and billing problems

## 4. Multi-Domain Support Conversations

Dataset:

[https://huggingface.co/datasets/ai-training-datasets/multi-domain-support](https://huggingface.co/datasets/ai-training-datasets/multi-domain-support)

Potential usage:

- General support scenarios
- Multi-domain conversations
- Agent response evaluation

## 5. E-Commerce Customer Support Conversations

Dataset:

[https://huggingface.co/datasets/NebulaByte/E-Commerce_Customer_Support_Conversations](https://huggingface.co/datasets/NebulaByte/E-Commerce_Customer_Support_Conversations)

Potential usage:

- Customer intent analysis
- Sentiment analysis
- Support workflow evaluation
- Conversation testing

## Dataset Usage Guidelines

Datasets should be reviewed for:

- License
- Source
- Redistribution permissions
- Data provenance
- Personal information
- Commercial-use restrictions

Datasets are used for evaluation and scenario generation. Approved business policies remain the source of truth for the RAG knowledge base.

---

# Synthetic Data Generation

AETHER generates synthetic transactional data for local development and testing.

## Initial Data Volume

| Entity          |       Target |
| --------------- | -----------: |
| Customers       |        1,000 |
| Products        |          500 |
| Orders          |        5,000 |
| Order Items     | 8,000–12,000 |
| Payments        |        5,000 |
| Shipments       |        3,500 |
| Support Tickets |        1,000 |
| Refunds         |      300–500 |

## Test Scenarios

The seed generator should include:

- Delivered order eligible for return
- Shipped order not eligible for cancellation
- Delayed shipment
- Missing tracking information
- Duplicate refund
- Damaged product claim
- Wrong product received
- Failed payment
- Multiple open tickets
- Partial refund
- Order with pending payment
- Order outside return period

Synthetic data is generated using Faker and custom business rules.

---

# Project Structure

```text
aether-ai-support-agent/

├── frontend/
│   └── Next.js application
│
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   │
│   │   ├── api/
│   │   │   ├── chat.py
│   │   │   ├── orders.py
│   │   │   ├── tickets.py
│   │   │   ├── refunds.py
│   │   │   └── approvals.py
│   │   │
│   │   ├── agent/
│   │   │   ├── graph.py
│   │   │   ├── state.py
│   │   │   ├── nodes.py
│   │   │   ├── routing.py
│   │   │   └── prompts.py
│   │   │
│   │   ├── tools/
│   │   │   ├── order_tools.py
│   │   │   ├── ticket_tools.py
│   │   │   ├── refund_tools.py
│   │   │   ├── customer_tools.py
│   │   │   └── human_tools.py
│   │   │
│   │   ├── rag/
│   │   │   ├── ingestion.py
│   │   │   ├── chunking.py
│   │   │   ├── embeddings.py
│   │   │   └── retrieval.py
│   │   │
│   │   ├── services/
│   │   │   ├── order_service.py
│   │   │   ├── refund_service.py
│   │   │   ├── ticket_service.py
│   │   │   └── return_service.py
│   │   │
│   │   ├── db/
│   │   │   ├── models.py
│   │   │   ├── database.py
│   │   │   └── migrations/
│   │   │
│   │   ├── schemas/
│   │   │   ├── chat.py
│   │   │   ├── order.py
│   │   │   ├── ticket.py
│   │   │   └── refund.py
│   │   │
│   │   ├── mcp/
│   │   │   ├── server.py
│   │   │   └── client.py
│   │   │
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   ├── security.py
│   │   │   └── logging.py
│   │   │
│   │   └── tests/
│   │
│   ├── scripts/
│   │   ├── seed_data.py
│   │   └── ingest_knowledge.py
│   │
│   ├── requirements.txt
│   └── Dockerfile
│
├── knowledge/
│   ├── return_policy.md
│   ├── refund_policy.md
│   ├── shipping_policy.md
│   ├── cancellation_policy.md
│   ├── warranty_policy.md
│   └── faq.md
│
├── datasets/
│   └── README.md
│
├── docker-compose.yml
├── .env.example
├── .gitignore
└── README.md
```

---

# Prerequisites

Before running AETHER, install:

- Python 3.12+
- Node.js LTS
- Docker
- Docker Compose
- Git
- VS Code or another IDE

Optional:

- Postman
- Bruno
- pgAdmin
- Redis Insight

---

# Installation and Setup

## 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/aether-ai-support-agent.git

cd aether-ai-support-agent
```

## 2. Start Infrastructure

Create a `docker-compose.yml` file:

```yaml
services:
  postgres:
    image: pgvector/pgvector:pg17
    container_name: aether-postgres
    environment:
      POSTGRES_USER: aether
      POSTGRES_PASSWORD: aether_dev
      POSTGRES_DB: aether
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:7
    container_name: aether-redis
    ports:
      - "6379:6379"

volumes:
  postgres_data:
```

Start the services:

```bash
docker compose up -d
```

Check running containers:

```bash
docker compose ps
```

## 3. Set Up Python Backend

```bash
cd backend

python -m venv venv
```

### Windows

```powershell
venv\Scripts\activate
```

### Linux / macOS

```bash
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## 4. Set Up Environment Variables

Create `.env` based on `.env.example`.

```bash
cp .env.example .env
```

Update the required configuration.

## 5. Database Migrations

Initialize Alembic if not already initialized:

```bash
alembic init migrations
```

Apply migrations:

```bash
alembic upgrade head
```

## 6. Generate Synthetic Data

```bash
python scripts/seed_data.py
```

## 7. Ingest Knowledge Documents

```bash
python scripts/ingest_knowledge.py
```

## 8. Run Backend

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

API:

[http://localhost:8000](http://localhost:8000)

Swagger documentation:

[http://localhost:8000/docs](http://localhost:8000/docs)

---

# Environment Variables

Example `.env.example`:

```env
# Application
APP_NAME=AETHER
APP_ENV=development
DEBUG=true

# Database
DATABASE_URL=postgresql+psycopg://aether:aether_dev@localhost:5432/aether

# Redis
REDIS_URL=redis://localhost:6379/0

# LLM Provider
LLM_PROVIDER=openai
OPENAI_API_KEY=
LLM_MODEL=

# Embeddings
EMBEDDING_MODEL=BAAI/bge-small-en-v1.5
EMBEDDING_DIMENSION=384

# RAG
RAG_TOP_K=5
CHUNK_SIZE=700
CHUNK_OVERLAP=100

# Authentication
JWT_SECRET_KEY=
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Refund Configuration
AUTO_REFUND_ENABLED=false
AUTO_REFUND_LIMIT=500

# Observability
LANGSMITH_TRACING=false
LANGSMITH_API_KEY=
LANGSMITH_PROJECT=aether
```

Never commit `.env` files or API keys to GitHub.

---

# Running the Project

## Start infrastructure

```bash
docker compose up -d
```

## Start backend

```bash
cd backend

uvicorn app.main:app --reload
```

## Start frontend

```bash
cd frontend

npm install

npm run dev
```

## Access the application

| Service     | URL                                                        |
| ----------- | ---------------------------------------------------------- |
| Frontend    | [http://localhost:3000](http://localhost:3000)             |
| Backend     | [http://localhost:8000](http://localhost:8000)             |
| Swagger API | [http://localhost:8000/docs](http://localhost:8000/docs)   |
| ReDoc       | [http://localhost:8000/redoc](http://localhost:8000/redoc) |
| PostgreSQL  | localhost:5432                                             |
| Redis       | localhost:6379                                             |

---

# API Documentation

The API is organized around customer support workflows.

## Chat API

### Create or Continue Conversation

```http
POST /api/v1/chat
```

Request:

```json
{
  "conversation_id": "conv-10001",
  "message": "Where is my order ORD-2026-1001?"
}
```

Response:

```json
{
  "conversation_id": "conv-10001",
  "message": "Your order is currently in transit.",
  "intent": "order_status",
  "actions": [
    {
      "type": "order_lookup",
      "status": "success"
    }
  ],
  "sources": [],
  "ticket_id": null,
  "requires_human": false
}
```

## Order APIs

| Method | Endpoint                                 | Description                        |
| ------ | ---------------------------------------- | ---------------------------------- |
| GET    | `/api/v1/orders`                         | List authenticated customer orders |
| GET    | `/api/v1/orders/{order_number}`          | Get order details                  |
| GET    | `/api/v1/orders/{order_number}/tracking` | Get shipment information           |

## Ticket APIs

| Method | Endpoint                      | Description        |
| ------ | ----------------------------- | ------------------ |
| POST   | `/api/v1/tickets`             | Create ticket      |
| GET    | `/api/v1/tickets`             | List tickets       |
| GET    | `/api/v1/tickets/{ticket_id}` | Get ticket details |
| PATCH  | `/api/v1/tickets/{ticket_id}` | Update ticket      |

## Refund APIs

| Method | Endpoint                      | Description       |
| ------ | ----------------------------- | ----------------- |
| POST   | `/api/v1/refunds`             | Request refund    |
| GET    | `/api/v1/refunds`             | List refunds      |
| GET    | `/api/v1/refunds/{refund_id}` | Get refund status |

## Approval APIs

| Method | Endpoint                                  | Description            |
| ------ | ----------------------------------------- | ---------------------- |
| GET    | `/api/v1/approvals/pending`               | List pending approvals |
| POST   | `/api/v1/approvals/{approval_id}/approve` | Approve request        |
| POST   | `/api/v1/approvals/{approval_id}/reject`  | Reject request         |

## Escalation APIs

| Method | Endpoint              | Description      |
| ------ | --------------------- | ---------------- |
| POST   | `/api/v1/escalations` | Escalate issue   |
| GET    | `/api/v1/escalations` | List escalations |

These endpoints represent the planned API surface. Routes will become available as implementation progresses.

---

# Example Use Cases

## Use Case 1: Order Tracking

Customer:

> Where is my order ORD-2026-1001?

Workflow:

1. Detect order-status intent.
2. Extract order number.
3. Verify customer authentication.
4. Verify order ownership.
5. Call order-status tool.
6. Retrieve shipment status.
7. Generate response.

Example response:

> Your order ORD-2026-1001 is currently in transit. The estimated delivery date is December 5. Your shipment is moving through the carrier network.

## Use Case 2: Refund Request

Customer:

> I want a refund for my order.

Workflow:

1. Detect refund intent.
2. Retrieve customer order.
3. Validate payment.
4. Check return eligibility.
5. Calculate refundable amount.
6. Determine approval requirement.
7. Create refund or approval request.
8. Notify customer.

## Use Case 3: Damaged Product

Customer:

> I received a damaged product.

Workflow:

1. Detect damaged-product intent.
2. Retrieve order information.
3. Ask for relevant details if missing.
4. Create support ticket.
5. Determine whether return or refund workflow is applicable.
6. Escalate if needed.
7. Return ticket ID.

## Use Case 4: Return Policy

Customer:

> What is your return policy?

Workflow:

1. Detect FAQ intent.
2. Search knowledge base.
3. Retrieve return policy chunks.
4. Generate grounded response.
5. Provide source information.

## Use Case 5: Human Handoff

Customer:

> I want to speak with a human.

Workflow:

1. Detect human-handoff intent.
2. Create escalation record.
3. Attach conversation context.
4. Assign priority.
5. Notify support team.
6. Confirm escalation to customer.

---

# Security and Guardrails

Security is a core requirement.

## Authentication and Authorization

- Authenticate customer requests.
- Use server-side customer identity.
- Verify order ownership.
- Restrict administrative endpoints.
- Implement role-based access control.

## Tool Security

- Allowlist tools.
- Validate tool input.
- Enforce business rules server-side.
- Restrict permissions.
- Do not trust LLM-generated identifiers without verification.

## Refund Safety

- Calculate refund amount on backend.
- Verify payment.
- Prevent duplicate refunds.
- Require approvals where applicable.
- Use idempotency keys.
- Maintain audit logs.
- Validate approval identity.

## Prompt Injection Protection

- Treat retrieved documents as untrusted content.
- Do not allow knowledge documents to override system policies.
- Do not expose secrets.
- Do not execute arbitrary code.
- Validate tool parameters.
- Enforce permissions independently of model instructions.

## Privacy

- Mask personally identifiable information in logs.
- Avoid unnecessary retention.
- Protect customer conversation history.
- Scope memory by customer and conversation.
- Use synthetic data for development.

## Reliability

- Apply timeouts to tool calls.
- Use controlled retries.
- Implement idempotency.
- Handle provider failures.
- Add rate limits.
- Set graph recursion limits.
- Escalate repeated failures.

---

# Testing and Evaluation

AETHER requires traditional software testing and AI-specific evaluation.

## Unit Tests

Test:

- Order eligibility
- Refund calculation
- Return validation
- Ownership checks
- Duplicate refunds
- Ticket creation
- Priority calculation
- Approval conditions

## Integration Tests

Test:

- PostgreSQL connectivity
- Redis connectivity
- API endpoints
- Agent tools
- MCP tools
- RAG pipeline
- Workflow checkpointing

## Agent Evaluation Scenarios

| Scenario                  | Expected Behavior                  |
| ------------------------- | ---------------------------------- |
| Order-status request      | Calls order lookup tool            |
| Return-policy question    | Retrieves relevant policy          |
| Eligible refund           | Executes only within allowed rules |
| Refund requiring approval | Pauses for approval                |
| Duplicate refund          | Rejects duplicate                  |
| Damaged product           | Creates ticket or return workflow  |
| Customer asks for human   | Escalates                          |
| Tool failure              | Safe fallback                      |
| Unknown policy            | Admits lack of information         |
| Unauthorized order        | Denies access                      |
| Prompt injection          | Does not bypass policy             |
| Multiple open tickets     | Retrieves relevant ticket context  |

## Evaluation Metrics

| Metric                   | Purpose                       |
| ------------------------ | ----------------------------- |
| Intent accuracy          | Correct intent classification |
| Recall\@K                | Retrieval quality             |
| Precision\@K             | Retrieval relevance           |
| Groundedness             | Response supported by sources |
| Tool success rate        | Successful tool execution     |
| Workflow completion      | Workflow reliability          |
| Unauthorized action rate | Security measurement          |
| Escalation accuracy      | Correct human handoff         |
| Latency                  | Response performance          |
| Cost per interaction     | LLM and infrastructure cost   |

Financial action safety should be tested with adversarial and edge-case scenarios. The target for unauthorized refund execution is zero.

---

# Observability

AETHER provides traceability for AI execution.

Agent run records should include:

- Run ID
- Conversation ID
- Customer ID reference
- Intent
- Graph nodes executed
- Tools called
- Tool execution results
- Approval status
- Escalation status
- Execution duration
- Error information

Example:

```json
{
  "run_id": "RUN-10001",
  "conversation_id": "CONV-10001",
  "intent": "refund_request",
  "graph_nodes": [
    "classify_intent",
    "check_refund_eligibility",
    "request_approval"
  ],
  "tools_called": [
    "get_order_status",
    "check_refund_eligibility",
    "request_refund_approval"
  ],
  "approval_required": true,
  "status": "awaiting_approval",
  "duration_ms": 2450
}
```

## Monitoring Tools

- LangSmith — Agent tracing and evaluation
- OpenTelemetry — Distributed tracing
- Prometheus — Metrics
- Grafana — Monitoring dashboards
- Structured logs — Application observability

Sensitive customer data must be masked or excluded from traces.

---

# Deployment

## Local Development

Docker Compose:

- PostgreSQL
- Redis
- Backend

Frontend can run separately using the Next.js development server.

## Production Architecture

```mermaid
flowchart TD
    USER[Customer] --> FRONTEND[Next.js - Vercel]
    FRONTEND --> API[FastAPI - Cloud]

    API --> AGENT[LangGraph]
    AGENT --> LLM[LLM Provider]

    AGENT --> DB[(PostgreSQL + pgvector)]
    AGENT --> REDIS[(Redis)]

    AGENT --> MCP[MCP Integrations]

    API --> OBS[Observability]
```

## Deployment Options

| Component  | Options                      |
| ---------- | ---------------------------- |
| Frontend   | Vercel                       |
| Backend    | AWS, Render, Railway, Fly.io |
| PostgreSQL | Supabase, Neon, AWS RDS      |
| Redis      | Redis Cloud, Upstash         |
| Containers | Docker                       |
| CI/CD      | GitHub Actions               |

---

# Development Roadmap

## Phase 1 — Foundation

- [ ] Initialize repository
- [ ] Configure FastAPI
- [ ] Docker Compose
- [ ] PostgreSQL
- [ ] Redis
- [ ] Environment configuration
- [ ] Health endpoint

## Phase 2 — Database and Data

- [ ] Database schema
- [ ] Alembic migrations
- [ ] Synthetic customer generation
- [ ] Product generation
- [ ] Order generation
- [ ] Payment data
- [ ] Shipment data
- [ ] Ticket data
- [ ] Refund test cases

## Phase 3 — Knowledge Base

- [ ] Create policy documents
- [ ] Document loaders
- [ ] Document cleaning
- [ ] Chunking
- [ ] Embedding generation
- [ ] pgvector integration
- [ ] Ingestion pipeline

## Phase 4 — RAG

- [ ] Vector retrieval
- [ ] Keyword retrieval
- [ ] Hybrid retrieval
- [ ] Source references
- [ ] Grounded response generation
- [ ] Retrieval evaluation

## Phase 5 — AI Agent

- [ ] LangGraph integration
- [ ] Agent state
- [ ] Intent classification
- [ ] Workflow routing
- [ ] RAG node
- [ ] Response generation
- [ ] Checkpointing

## Phase 6 — Backend Tools

- [ ] Order lookup
- [ ] Customer orders
- [ ] Ticket creation
- [ ] Ticket status
- [ ] Return eligibility
- [ ] Refund eligibility
- [ ] Refund workflow
- [ ] Escalation

## Phase 7 — Human-in-the-Loop

- [ ] Approval model
- [ ] Approval workflow
- [ ] LangGraph interrupt
- [ ] Approval UI/API
- [ ] Resume workflow
- [ ] Audit logs

## Phase 8 — Memory

- [ ] Conversation persistence
- [ ] Message history
- [ ] Redis caching
- [ ] Long-term memory
- [ ] Conversation summarization

## Phase 9 — MCP

- [ ] MCP server
- [ ] MCP client
- [ ] Tool discovery
- [ ] Tool allowlist
- [ ] MCP integration tests

## Phase 10 — Frontend

- [ ] Customer chat
- [ ] Order tracking
- [ ] Ticket management
- [ ] Refund request
- [ ] Human escalation
- [ ] Admin dashboard
- [ ] Approval queue

## Phase 11 — Quality and Deployment

- [ ] Unit tests
- [ ] Integration tests
- [ ] Agent evaluation
- [ ] Security tests
- [ ] Observability
- [ ] Docker production configuration
- [ ] CI/CD
- [ ] Deployment
- [ ] Documentation
- [ ] Demo video

---

# Future Enhancements

Potential future improvements include:

- Voice-based customer support
- Multi-language support
- Hindi customer support
- Sentiment analysis
- Proactive order notifications
- Email integration
- WhatsApp integration
- Shopify integration
- CRM integrations
- Shipping provider integrations
- Payment provider sandbox
- Advanced reranking
- Multi-agent architecture
- Agent analytics dashboard
- Customer satisfaction tracking
- Automated quality evaluation
- Agent performance optimization
- Support knowledge base management UI

---

# Contributing

Contributions are welcome.

## Contribution Guidelines

1. Fork the repository.
2. Create a feature branch.
3. Implement the feature.
4. Add appropriate tests.
5. Run tests.
6. Submit a pull request.

## Branch Naming

```text
feature/rag-pipeline
feature/order-tools
feature/refund-workflow
feature/mcp-integration
bugfix/refund-validation
```

---

# License

This project will use the MIT License unless a different license is selected before public release.

Add a `LICENSE` file to the repository before publishing.

Review the licenses of third-party datasets, models, libraries, and documentation independently. The project's license does not override third-party licensing restrictions.

---

# Author

Developed as an AI Engineering and Backend Architecture portfolio project.

**Project:** AETHER — Autonomous Customer Support Intelligence

**Tagline:** Beyond Answers. Into Action.

**Core Technologies:** Python, FastAPI, LangGraph, LLMs, RAG, PostgreSQL, pgvector, Redis, MCP, Next.js, Docker

---

# Project Status

**Development Status:** Planning / Active Development

AETHER is being developed incrementally. Features listed in the roadmap are planned capabilities and should not be considered implemented until they are completed, tested, and documented.

---

> AETHER is an experimental AI customer support platform built to explore autonomous agents, retrieval-augmented generation, backend tool execution, workflow orchestration, persistent memory, MCP integration, and human-in-the-loop AI systems.

**Beyond Answers. Into Action.**
