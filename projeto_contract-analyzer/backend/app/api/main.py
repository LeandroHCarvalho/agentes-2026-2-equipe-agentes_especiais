import os
import sys
import tempfile
import time
from pathlib import Path
from fastapi import FastAPI, UploadFile, File, HTTPException, Response, status
from fastapi.middleware.cors import CORSMiddleware

# Resolve o caminho do diretório raiz do projeto e adiciona ao sys.path
root_dir = Path(__file__).resolve().parent.parent.parent
if str(root_dir) not in sys.path:
    sys.path.insert(0, str(root_dir))

# Imports dos módulos internos do projeto
from app.application.analyze_contract import PipelineAnaliseContrato
from app.domain.models import ResultadoAnaliseContrato

# Limite recomendado de tamanho de arquivo (ex: 20 MB)
MAX_FILE_SIZE = 20 * 1024 * 1024

app = FastAPI(
    title="Contract Analyzer API",
    description="API REST para leitura, extração de dados e auditoria legal de contratos de locação.",
    version="1.0.0",
)

# Configuração de CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Em produção, substitua pelas origens permitidas
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Instancia o pipeline uma única vez para reaproveitar os serviços (ex: TF-IDF)
pipeline = PipelineAnaliseContrato()


@app.get("/", tags=["Health Check"])
def health_check():
    """Rota simples para verificar se a API está online."""
    return {"status": "ok", "message": "API Analisador de Contratos está operacional."}


@app.post(
    "/analisar-contrato",
    response_model=ResultadoAnaliseContrato,
    status_code=status.HTTP_200_OK,
    tags=["Auditoria de Contratos"],
    summary="Analisa um contrato PDF enviado pelo usuário",
)
async def analisar_contrato(
    response: Response,
    file: UploadFile = File(...),
):
    """
    Recebe um arquivo PDF de contrato de locação, extrai os dados estruturados
    e realiza a auditoria jurídica de conformidade com a Lei nº 8.245/1991.
    """
    # 1. Validação de extensão e MIME type
    is_pdf_extension = file.filename and file.filename.lower().endswith(".pdf")
    is_pdf_mime = file.content_type in ["application/pdf", "application/x-pdf"]

    if not (is_pdf_extension and is_pdf_mime):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Formato de arquivo inválido. Por favor, envie um arquivo PDF válido (.pdf).",
        )

    tmp_path = None
    inicio_req = time.perf_counter()
    try:
        # 2. Leitura dos bytes do arquivo e validação de tamanho
        content = await file.read()
        if len(content) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"O arquivo excede o limite máximo permitido de {MAX_FILE_SIZE // (1024 * 1024)} MB.",
            )

        # 3. Escrita segura no arquivo temporário (fechando o handler antes do uso no pipeline)
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
            tmp_file.write(content)
            tmp_path = tmp_file.name

        # 4. Execução do pipeline síncrono/pesado
        resultado = pipeline.executar(tmp_path)
        obs = getattr(pipeline, "ultima_observabilidade", {})
        endpoint_ms = round((time.perf_counter() - inicio_req) * 1000, 2)

        response.headers["X-LLM-Model-Used"] = str(obs.get("final_model", pipeline.llm_client.model))
        response.headers["X-LLM-Total-Tokens"] = str(obs.get("total_tokens", 0))
        response.headers["X-Endpoint-Latency-Ms"] = str(endpoint_ms)

        return resultado

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao processar a análise do contrato: {str(e)}",
        )

    finally:
        # 5. Limpeza garantida do arquivo temporário
        if tmp_path and os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except OSError:
                pass