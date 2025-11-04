"""
Drug Interaction Safety Checker - FastAPI Backend Server
Provides RESTful API endpoints for frontend consumption
"""

import os
import sys
import json
import asyncio
from typing import Dict, Any, Optional, List
from fastapi import FastAPI, HTTPException, Request, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel
import uvicorn
import shutil
from pathlib import Path

# Add project path to sys.path
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.append(current_dir)

# Import Agent
from agent.agent import Agent

# ==================== Data Models ====================

class QueryRequest(BaseModel):
    """Query request model"""
    query: str
    show_reasoning: bool = True
    enable_reflection: bool = True

class QueryResponse(BaseModel):
    """Query response model"""
    success: bool
    answer: str
    reasoning: Optional[str] = None
    error: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
    references: Optional[List[Dict[str, Any]]] = None

class HealthResponse(BaseModel):
    """Health check response model"""
    status: str
    message: str
    version: str

class UploadResponse(BaseModel):
    """File upload response model"""
    success: bool
    message: str
    files_processed: int
    documents_added: int
    total_chunks: int
    error: Optional[str] = None
    details: Optional[List[Dict[str, Any]]] = None

# ==================== FastAPI Application ====================

app = FastAPI(
    title="Drug Interaction Safety Checker API",
    description="Drug safety intelligent checking system based on RAG and AI Agent technology",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],  # React development server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==================== Global Variables ====================

# Agent instance (lazy initialization)
# Modify this file to force reload Agent instance
# Optimization: web search chunk_size=300, max 100 chunks
# Version for force reload: v2
_agent_instance: Optional[Agent] = None

# Upload file configuration
UPLOAD_DIR = Path(current_dir) / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

# Supported file types
ALLOWED_EXTENSIONS = {'.txt', '.pdf', '.docx', '.doc', '.md'}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

def get_agent() -> Agent:
    """Get Agent instance (singleton pattern)"""
    global _agent_instance
    if _agent_instance is None:
        try:
            _agent_instance = Agent(debug=True, enable_reflection=False)  # Disable reflection for speed optimization
            print("Agent instance initialized successfully (debug=True, enable_reflection=False - speed optimization mode)")
        except Exception as e:
            print(f"Agent initialization failed: {e}")
            raise HTTPException(status_code=500, detail=f"Agent initialization failed: {str(e)}")
    return _agent_instance

# ==================== API Routes ====================

@app.get("/", response_model=HealthResponse)
async def root():
    """Root endpoint - health check"""
    return HealthResponse(
        status="healthy",
        message="Drug Interaction Safety Checker API is running normally",
        version="1.0.0"
    )

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    try:
        # Try to initialize Agent to check system status
        agent = get_agent()
        return HealthResponse(
            status="healthy",
            message="System running normally, Agent is ready",
            version="1.0.0"
        )
    except Exception as e:
        return HealthResponse(
            status="error",
            message=f"System error: {str(e)}",
            version="1.0.0"
        )

@app.post("/api/query", response_model=QueryResponse)
async def query_drug_interaction(request: QueryRequest):
    """
    Drug interaction query endpoint

    Args:
        request: Query request containing user question and configuration options

    Returns:
        QueryResponse: Contains AI-generated drug safety recommendations
    """
    try:
        # Validate input
        if not request.query or not request.query.strip():
            raise HTTPException(status_code=400, detail="Query content cannot be empty")

        # Get Agent instance
        agent = get_agent()

        # Execute query
        print(f"Received query: {request.query}")

        answer, reasoning, references = agent.query(
            user_query=request.query,
            show_reasoning=request.show_reasoning
        )

        print(f"Query completed, answer length: {len(answer)} chars, reasoning length: {len(reasoning)} chars, references count: {len(references)}")

        return QueryResponse(
            success=True,
            answer=answer,
            reasoning=reasoning if request.show_reasoning else None,
            references=references,
            metadata={
                "query": request.query,
                "show_reasoning": request.show_reasoning,
                "enable_reflection": request.enable_reflection,
                "answer_length": len(answer),
                "reasoning_length": len(reasoning) if reasoning else 0,
                "references_count": len(references)
            }
        )

    except HTTPException:
        raise
    except Exception as e:
        print(f"Query failed: {str(e)}")
        return QueryResponse(
            success=False,
            answer="",
            error=f"Query processing failed: {str(e)}",
            metadata={"query": request.query}
        )

@app.post("/api/query_stream")
async def query_drug_interaction_stream(request: QueryRequest):
    """
    Drug interaction query endpoint (streaming response)
    Supports real-time streaming of reasoning process and answers
    """
    async def event_generator():
        try:
            # Validate input
            if not request.query or not request.query.strip():
                yield f"data: {json.dumps({'type': 'error', 'content': 'Query content cannot be empty'}, ensure_ascii=False)}\n\n"
                return

            # Get Agent instance
            agent = get_agent()
            print(f"Received streaming query: {request.query}")

            # Use generator pattern to get real-time streaming output
            reasoning_started = False
            answer_started = False

            # Call Agent's generator method
            for event in agent.query_generator(
                user_query=request.query,
                show_reasoning=request.show_reasoning,
                enable_reflection=request.enable_reflection
            ):
                event_type = event.get('type')
                content = event.get('content', '')

                if event_type == 'reasoning':
                    if not reasoning_started:
                        yield f"data: {json.dumps({'type': 'reasoning_start'}, ensure_ascii=False)}\n\n"
                        reasoning_started = True
                    # Stream reasoning content in real-time
                    yield f"data: {json.dumps({'type': 'reasoning', 'content': content}, ensure_ascii=False)}\n\n"
                    await asyncio.sleep(0.001)  # Small delay for frontend rendering

                elif event_type == 'reasoning_end':
                    yield f"data: {json.dumps({'type': 'reasoning_end'}, ensure_ascii=False)}\n\n"

                elif event_type == 'answer':
                    if not answer_started:
                        yield f"data: {json.dumps({'type': 'answer_start'}, ensure_ascii=False)}\n\n"
                        answer_started = True
                    # Stream answer content in real-time
                    yield f"data: {json.dumps({'type': 'answer', 'content': content}, ensure_ascii=False)}\n\n"
                    await asyncio.sleep(0.001)

                elif event_type == 'answer_end':
                    yield f"data: {json.dumps({'type': 'answer_end'}, ensure_ascii=False)}\n\n"

                elif event_type == 'references':
                    yield f"data: {json.dumps({'type': 'references', 'content': content}, ensure_ascii=False)}\n\n"

                elif event_type == 'done':
                    yield f"data: {json.dumps({'type': 'done'}, ensure_ascii=False)}\n\n"
                    print(f"Streaming query completed")
                    break

                elif event_type == 'error':
                    yield f"data: {json.dumps({'type': 'error', 'content': content}, ensure_ascii=False)}\n\n"
                    break

        except Exception as e:
            print(f"Streaming query failed: {str(e)}")
            yield f"data: {json.dumps({'type': 'error', 'content': str(e)}, ensure_ascii=False)}\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")

@app.get("/api/examples")
async def get_examples():
    """Get example queries"""
    examples = [
        {
            "category": "单药查询",
            "examples": [
                "阿司匹林的副作用有哪些？",
                "布洛芬的适应症是什么？",
                "华法林的用法用量如何？"
            ]
        },
        {
            "category": "药物相互作用",
            "examples": [
                "阿司匹林和华法林可以一起服用吗？",
                "布洛芬和对乙酰氨基酚哪个更安全？",
                "我在服用阿司匹林、氯吡格雷、阿托伐他汀，有什么风险？"
            ]
        },
        {
            "category": "用药建议",
            "examples": [
                "高血压患者可以服用阿司匹林吗？",
                "孕妇可以服用布洛芬吗？",
                "老年人服用华法林需要注意什么？"
            ]
        }
    ]
    return {"examples": examples}

@app.get("/api/config")
async def get_config():
    """Get system configuration information"""
    try:
        from agent.config_loader import get

        config_info = {
            "product_name": get('business.product_name', '药物相互作用智能检查器'),
            "brand_name": get('business.brand_name', 'MedSafe'),
            "local_knowledge_scope": get('business.local_knowledge_scope', 'FDA/CFDA批准的常用药物数据库'),
            "disclaimer": get('business.disclaimer', '本系统仅供医疗专业人员参考'),
            "high_risk_drugs": get('business.high_risk_drugs', []),
            "openai_model": get('openai.model', 'gpt-4o'),
            "enable_reflection": get('agent.enable_reflection', True)
        }

        return {"config": config_info}

    except Exception as e:
        return {"error": f"Configuration fetch failed: {str(e)}"}

@app.post("/api/upload", response_model=UploadResponse)
async def upload_documents(
    files: List[UploadFile] = File(...),
    reset: bool = False,
    chunk_size: int = 300  # Lower default chunk_size for better segmentation of short documents
):
    """
    Upload documents and insert into vector database

    Args:
        files: List of uploaded files (supports .txt, .pdf, .docx, .doc, .md)
        reset: Whether to reset database (delete existing data)
        chunk_size: Size of text chunks for document processing

    Returns:
        UploadResponse: Response containing processing results
    """
    try:
        from database.ingest import ingest_documents

        if not files:
            raise HTTPException(status_code=400, detail="No files selected")

        # Validate files
        uploaded_files = []
        file_details = []

        for file in files:
            # Check file extension
            file_ext = Path(file.filename).suffix.lower()
            if file_ext not in ALLOWED_EXTENSIONS:
                raise HTTPException(
                    status_code=400,
                    detail=f"Unsupported file type: {file.filename}. Supported types: {', '.join(ALLOWED_EXTENSIONS)}"
                )

            # Check file size
            file.file.seek(0, 2)  # Move to end of file
            file_size = file.file.tell()
            file.file.seek(0)  # Reset to beginning

            if file_size > MAX_FILE_SIZE:
                raise HTTPException(
                    status_code=400,
                    detail=f"File {file.filename} too large ({file_size / 1024 / 1024:.2f}MB), maximum supported is {MAX_FILE_SIZE / 1024 / 1024}MB"
                )

            # Save file to temporary directory
            file_path = UPLOAD_DIR / file.filename
            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)

            uploaded_files.append(file_path)
            file_details.append({
                "filename": file.filename,
                "size": file_size,
                "type": file_ext
            })

        print(f"Received {len(uploaded_files)} file upload request(s)")
        print(f"File list: {[f.filename for f in files]}")

        # Read file contents
        documents = []
        for file_path in uploaded_files:
            try:
                file_ext = file_path.suffix.lower()

                if file_ext in {'.txt', '.md'}:
                    # Process text files
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    documents.append((file_path.name, content))
                    print(f"Successfully read text file: {file_path.name}")

                elif file_ext == '.pdf':
                    # Parse PDF files using LlamaParse
                    try:
                        from parsing.docparsing import parse_single_file
                        filename, content = parse_single_file(
                            str(file_path),
                            verbose=True,
                            language="ch_sim"
                        )
                        documents.append((filename, content))
                        print(f"Successfully parsed PDF file: {filename}")
                    except Exception as parse_error:
                        print(f"PDF parsing failed {file_path.name}: {parse_error}")
                        continue

                else:
                    # Other formats not yet supported
                    print(f"Warning: {file_path.name} format not yet supported, skipping")
                    continue

            except Exception as e:
                print(f"Processing file {file_path.name} failed: {e}")
                continue

        if not documents:
            raise HTTPException(status_code=400, detail="No processable document content")

        # Insert into database
        print(f"Starting to process {len(documents)} document(s)...")
        print(f"Using chunk_size={chunk_size} for text segmentation")
        result = ingest_documents(
            documents,
            collection_name="medicine_docs",
            host="localhost",
            port="19530",
            chunk_size=chunk_size,  # Use the passed chunk_size parameter
            reset=reset
        )

        print(f"Document processing completed: added {result['entities_added']} entities")

        return UploadResponse(
            success=True,
            message=f"Successfully uploaded and processed {len(documents)} document(s)",
            files_processed=len(documents),
            documents_added=result['documents'],
            total_chunks=result['total_chunks'],
            details=[
                {
                    **detail,
                    "chunks": next(
                        (d['chunks'] for d in result['document_details'] if d['filename'] == detail['filename']),
                        0
                    )
                }
                for detail in file_details
            ]
        )

    except HTTPException:
        raise
    except Exception as e:
        import traceback
        error_detail = f"Document processing failed: {str(e)}\n{traceback.format_exc()}"
        print(error_detail)
        return UploadResponse(
            success=False,
            message="Document upload failed",
            files_processed=0,
            documents_added=0,
            total_chunks=0,
            error=str(e)
        )

# ==================== Error Handling ====================

@app.exception_handler(404)
async def not_found_handler(request: Request, exc: HTTPException):
    """404 error handler"""
    return JSONResponse(
        status_code=404,
        content={"error": "Endpoint not found", "path": str(request.url)}
    )

@app.exception_handler(500)
async def internal_error_handler(request: Request, exc: HTTPException):
    """500 error handler"""
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error", "detail": str(exc)}
    )

# ==================== Startup Configuration ====================

if __name__ == "__main__":
    print("=" * 60)
    print("Starting Drug Interaction Safety Checker API Server...")
    print("=" * 60)
    print("API Documentation: http://localhost:8000/docs")
    print("Health Check: http://localhost:8000/health")
    print("Query Endpoint: http://localhost:8000/api/query")
    print("Upload Endpoint: http://localhost:8000/api/upload")
    print("=" * 60)

    uvicorn.run(
        "api_server:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
