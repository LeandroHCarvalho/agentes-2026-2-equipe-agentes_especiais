import sys
from app.application.analyze_contract import PipelineAnaliseContrato

def main():
    caminho_pdf = "tests/fixtures/contrato_exemplo.pdf"
    if len(sys.argv) > 1:
        caminho_pdf = sys.argv[1]
        
    pipeline = PipelineAnaliseContrato()
    pipeline.executar(caminho_pdf)

if __name__ == "__main__":
    main()