# 🏎️ Formula 1 RAG Ingestion Pipeline & AWS Fargate Deployment

[![Python 3.13](https://img.shields.io/badge/Python-3.13-blue.svg?style=flat-square&logo=python)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.141.1-009688.svg?style=flat-square&logo=fastapi)](https://fastapi.tiangolo.com/)
[![FAISS](https://img.shields.io/badge/FAISS-CPU_1.15-orange.svg?style=flat-square)](https://github.com/facebookresearch/faiss)
[![Terraform](https://img.shields.io/badge/Terraform-IaC-844FBA.svg?style=flat-square&logo=terraform)](https://www.terraform.io/)
[![Docker](https://img.shields.io/badge/Docker-Container-2496ED.svg?style=flat-square&logo=docker)](https://www.docker.com/)
[![AWS](https://img.shields.io/badge/AWS-Fargate_%26_S3-FF9900.svg?style=flat-square&logo=amazon-aws)](https://aws.amazon.com/)

A production-grade, end-to-end **Retrieval-Augmented Generation (RAG)** ingestion and retrieval system built to process F1 technical rules, driver paths, and statistics. 

This project demonstrates clean software engineering principles for AI systems: document parsing, recursive character chunking, embedding generation using state-of-the-art Hugging Face models, vector indexing with FAISS, local interactive search, and cloud-native containerized hosting on **AWS ECS Fargate** with infrastructure defined as code via **Terraform**.

---

## 🏗️ System Architecture

### 1. Local Ingestion & Indexing Pipeline
```mermaid
graph LR
    subgraph Data Source
        A1["F1 Specs (PDF)"]
        A2["F1 Pathway (PDF)"]
        A3["World Champs (TXT)"]
    end

    subgraph Step 1: Chunking
        B["chunking.py"]
        C["processed_chunks.json"]
        A1 & A2 & A3 --> B
        B --> C
    end

    subgraph Step 2: Embeddings
        D["embedding.py"]
        E["all-MiniLM-L6-v2"]
        F["processed_embeddings.json"]
        C --> D
        E --> D
        D --> F
    end

    subgraph Step 3: Indexing
        G["build_index.py"]
        H["faiss_index.bin"]
        I["faiss_index_mapping.json"]
        F --> G
        G --> H
        G --> I
    end
```

### 2. Cloud Deployment Architecture (AWS Serverless)
```mermaid
graph TD
    User["User / API Client"] -->|HTTP GET /search| ALB["Application Load Balancer (Port 80)"]
    ALB -->|Forward| ECS["AWS ECS Fargate Task (Port 8000)"]
    
    subgraph ECS Task Container [FastAPI App]
        Direction["app.py / retriever.py"]
    end
    
    S3["Amazon S3 Bucket"] -->|Download Index on Startup| ECS
    Direction -->|Vector Search| FAISS["In-Memory FAISS Index"]
    Direction -->|Embed query| HF["all-MiniLM-L6-v2 Model"]
```

---

## 📂 Project Structure

```text
├── Data/                              # Raw source files and generated outputs
│   ├── f1 specs and regulations.pdf   # Raw F1 Technical Rules
│   ├── f1 driver pathway.pdf          # Raw Career Path PDF
│   ├── f1 world champs.txt            # Raw Championship Stats
│   ├── processed_chunks.json          # Intermediate parsed chunks
│   ├── processed_embeddings.json      # Combined chunk + vector embeddings
│   ├── faiss_index.bin                # Compiled FAISS index binary database
│   └── faiss_index_mapping.json       # Lightweight ID-to-chunk metadata lookup
│
├── terraform/                         # Terraform Infrastructure as Code
│   ├── main.tf                        # Provisions VPC, ECR, ECS Fargate, ALB, S3 & IAM
│   ├── variables.tf                   # Declares region and naming variables
│   └── outputs.tf                     # Returns repository URL, bucket names, and live API IP
│
├── chunking.py                        # Scans Data/ directory and splits texts
├── embedding.py                       # Encodes text chunks into dense 384d vectors
├── build_index.py                     # Generates FAISS index and mappings
├── retriever.py                       # Runs a fast interactive command-line search session
├── app.py                             # Exposes vector search as a FastAPI REST API (boto3 enabled)
├── Dockerfile                         # Container configuration for AWS ECS deployment
├── .gitignore                         # Prevents pushing virtualenv/large indexes to Git
└── requirements.txt                   # Local project requirements
```

---

## ⚡ Local Setup & Execution

### 1. Prerequisites & Virtual Env
Ensure you are using standard **Python 3.13** (Windows installation). Clone the repository and configure your environment:
```powershell
# Create and activate virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# Install required packages
pip install -r requirements.txt
```

### 2. Run the Ingestion Pipeline
Execute the pipeline stages sequentially to build the index:

```powershell
# Stage 1: Load documents and split into overlapping text chunks
python chunking.py

# Stage 2: Load SentenceTransformer and generate embedding vectors
python embedding.py

# Stage 3: Build the FAISS L2 Flat index database and mappings
python build_index.py
```

### 3. Query the Database Interactively
Run the beginner-friendly CLI query tool. The embedding model and FAISS database load **once** into memory, offering near-instant semantic lookup for successive questions:
```powershell
python retriever.py
```
*Example input:* `How many championships has Michael Schumacher won?`

### 4. Start the Local API Server
Test the search API using FastAPI and Uvicorn:
```powershell
uvicorn app:app --reload --port 8000
```
Query via browser or `curl`:
`http://127.0.0.1:8000/search?q=what is the budget cap`

---

## ☁️ Cloud Deployment (AWS ECS Fargate & S3 via Terraform)

To ensure high reliability and zero downtime, we decouple code from data. The FastAPI Docker image is kept lightweight (only code and model dependencies are compiled). When the ECS Fargate task boots, it uses **boto3** to pull the compiled `faiss_index.bin` and mapping files from **Amazon S3** based on environment configurations.

### Infastructure Provisioning Steps:

1. **Deploy ECR & S3 Bucket**:
   Navigate to the `terraform/` directory and apply the initialization plan:
   ```bash
   cd terraform
   terraform init
   terraform apply
   ```
   *Take note of the outputted ECR Repository URL and S3 Bucket name.*

2. **Authenticate, Build & Push Container to ECR**:
   Navigate back to the project root and push your Docker image:
   ```bash
   # Login to ECR
   aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <AWS_ACCOUNT_ID>.dkr.ecr.us-east-1.amazonaws.com

   # Build container image
   docker build -t f1-rag-system .

   # Tag and Push to ECR
   docker tag f1-rag-system:latest <AWS_ACCOUNT_ID>.dkr.ecr.us-east-1.amazonaws.com/f1-rag-system:latest
   docker push <AWS_ACCOUNT_ID>.dkr.ecr.us-east-1.amazonaws.com/f1-rag-system:latest
   ```

3. **Upload FAISS Indices to S3**:
   Upload the local indices to your AWS S3 bucket:
   ```bash
   aws s3 cp Data/faiss_index.bin s3://<S3_BUCKET_NAME>/faiss_index.bin
   aws s3 cp Data/faiss_index_mapping.json s3://<S3_BUCKET_NAME>/faiss_index_mapping.json
   ```

4. **Complete AWS Service Setup**:
   Return to `terraform/` and run apply again to spin up Fargate Tasks, Application Load Balancers, Security Groups, and IAM Roles:
   ```bash
   cd terraform
   terraform apply
   ```
   Once finished, copy the `api_endpoint` output (e.g. `http://f1-rag-system-alb-xxxx.elb.amazonaws.com/search?q=query`) and query your live system!

---

## 🛠️ Tech Stack & Library Credits
* **SentenceTransformers (`all-MiniLM-L6-v2`)**: Generates 384-dimensional dense vector embeddings optimized for semantic search.
* **FAISS (Facebook AI Similarity Search)**: Efficient CPU-based vector indexing and similarity searches using L2 distances.
* **LangChain Community Loaders**: Out-of-the-box loading and encoding parsing for raw PDF and raw TXT data.
* **FastAPI & Uvicorn**: Lightweight, fast asynchronous REST API routing and application server.
* **AWS SDK (Boto3)**: Integrated S3 resource interactions for decoupled system configuration.
* **Terraform**: Declarative deployment configuration ensuring modular infrastructure maintenance.
