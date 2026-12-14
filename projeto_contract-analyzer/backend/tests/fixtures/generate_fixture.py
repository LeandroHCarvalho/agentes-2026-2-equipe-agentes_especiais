from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import textwrap

def gerar_contrato_sintetico_pdf(caminho_arquivo="tests/fixtures/contrato_exemplo.pdf"):
    c = canvas.Canvas(caminho_arquivo, pagesize=letter)
    
    texto_contrato = [
        "INSTRUMENTO PARTICULAR DE CONTRATO DE LOCAÇÃO DE IMÓVEL RESIDENCIAL",
        "",
        "Pelo presente instrumento particular, de um lado:",
        "",
        "LOCADOR: CARLOS EDUARDO MENDES, brasileiro, casado, administrador, portador da Cédula de Identidade RG nº 12.345.678-SSP/ES e inscrito no CPF/MF sob o nº 123.456.789-00, residente e domiciliado na Rua das Palmeiras, nº 45, Vitória/ES;",
        "",
        "E, de outro lado:",
        "",
        "LOCATÁRIO: JOÃO PEDRO DA SILVA, brasileiro, solteiro, engenheiro de software, portador da Cédula de Identidade RG nº 98.765.432-SSP/ES e inscrito no CPF/MF sob o nº 987.654.321-11, residente e domiciliado na Cidade de Vila Velha/ES.",
        "",
        "As partes acima qualificadas têm, entre si, justo e contratado o presente Contrato de Locação Residencial, mediante as seguintes cláusulas e condições:",
        "",
        "CLÁUSULA 1ª – DO OBJETO E DESTINAÇÃO",
        "1.1 O objeto da presente locação é o imóvel residencial situado na Rua das Flores, nº 123, Bairro Centro, Cidade de Vitória, Estado do Espírito Santo, CEP 29000-000.",
        "1.2 O imóvel destina-se exclusivamente ao uso residencial do LOCATÁRIO e de sua família, sendo expressamente vedada a mudança de destinação, a sublocação, a cessão ou o empréstimo, no todo ou em parte, sem o prévio e formal consentimento do LOCADOR.",
        "",
        "CLÁUSULA 2ª – DO VALOR, VENCIMENTO E REAJUSTE",
        "2.1 O valor do aluguel mensal ajustado é de R$ 2.500,00 (dois mil e quinhentos reais), devendo ser pago impreterivelmente até o dia 05 (cinco) de cada mês subsequente ao vencido, mediante transferência bancária ou PIX na conta do LOCADOR.",
        "2.2 O valor do aluguel será reajustado a cada período de 12 (doze) meses, tomando-se como base a variação acumulada do IGP-M (Índice Geral de Preços - Mercado) divulgado pela Fundação Getúlio Vargas (FGV).",
        "",
        "CLÁUSULA 3ª – DAS TAXAS, CONDOMÍNIO E ENCARGOS",
        "3.1 Além do valor do aluguel, incumbe ao LOCATÁRIO o pagamento mensal dos encargos acessórios de locação, incluindo o Imposto Predial e Territorial Urbano (IPTU) no valor de R$ 100,00 mensais e a cota ordinária de Condomínio no valor fixado de R$ 400,00 mensais.",
        "3.2 PARÁGRAFO ÚNICO (DA COBRANÇA EXTRAORDINÁRIA): O LOCATÁRIO também arcará integralmente com as cobranças de Fundo de Reserva extraordinário, taxas de obras de expansão, pintura de fachada e melhorias estruturais aprovadas nas assembleias do condomínio durante todo o período da locação.",
        "",
        "CLÁUSULA 4ª – DO PRAZO DA LOCAÇÃO",
        "4.1 A presente locação é celebrada pelo prazo determinado de 30 (trinta) meses, iniciando-se na data de assinatura deste instrumento e encerrando-se na data correspondente após 30 meses, data em que o LOCATÁRIO obriga-se a restituir o imóvel totalmente livre e desocupado.",
        "",
        "CLÁUSULA 5ª – DA GARANTIA LOCATÍCIA",
        "5.1 Para garantir o fiel e exato cumprimento de todas as obrigações pecuniárias e legais assumidas neste contrato, exige-se do LOCATÁRIO a prestação de Caução em dinheiro no montante equivalente a 3 (três) aluguéis vigentes (R$ 7.500,00) E TAMBÉM a indicação de 01 (um) Fiador proprietário de imóvel quitado, sob pena de recusa da entrega das chaves.",
        "",
        "CLÁUSULA 6ª – DA CONSERVAÇÃO, MANUTENÇÃO E REFORMAS",
        "6.1 O LOCATÁRIO declara receber o imóvel no estado em que se encontra, comprometendo-se a mantê-lo limpo e conservado.",
        "6.2 PARÁGRAFO ÚNICO (DAS REFORMAS E ESTRUTURA): Fica pactuado que todas as benfeitorias necessárias e os reparos de caráter estrutural que se fizerem urgentes no imóvel — tais como vazamentos e infiltrações em tubulações centrais, vícios de construção ou rachaduras no telhado — serão de responsabilidade financeira exclusiva do LOCATÁRIO, sem direito a qualquer retenção ou indenização por parte do LOCADOR.",
        "",
        "CLÁUSULA 7ª – DA RESCISÃO ANTECIPADA E PENALIDADES",
        "7.1 Em caso de devolução do imóvel ou desocupação antecipada por iniciativa do LOCATÁRIO antes do término do prazo estipulado na Cláusula 4ª, este ficará obrigado ao pagamento de uma multa rescisória pré-fixada e irredutível correspondente a 50% (cinquenta por cento) do valor total dos aluguéis restantes até o final do contrato.",
        "7.2 A referida multa rescisória será aplicada em seu valor integral, sendo expressamente vedada qualquer redução proporcional em razão do tempo de contrato já cumprido pelo LOCATÁRIO.",
        "",
        "CLÁUSULA 8ª – DO FORO",
        "8.1 Para dirimir quaisquer questões oriundas do presente contrato, as partes elegem o Foro da Comarca de Vitória/ES, renunciando a qualquer outro, por mais privilegiado que seja.",
        "",
        "E, por estarem assim justos e contratados, assinam o presente instrumento em 02 (duas) vias de igual teor e forma.",
        "",
        "Vitória/ES, 10 de janeiro de 2026."
    ]

    y = 730
    margem_esquerda = 40
    largura_maxima_caracteres = 90

    for paragrafo in texto_contrato:
        # Quebra linhas longas em várias linhas curtas para não estourar a margem
        linhas_quebradas = textwrap.wrap(paragrafo, width=largura_maxima_caracteres) if paragrafo else [""]
        
        for linha in linhas_quebradas:
            if y < 50:
                c.showPage()
                y = 730
            
            is_titulo = "INSTRUMENTO" in linha or "CLÁUSULA" in linha
            c.setFont("Helvetica-Bold" if is_titulo else "Helvetica", 9)
            c.drawString(margem_esquerda, y, linha)
            y -= 12
        
        y -= 4 # Espaçamento entre parágrafos

    c.save()
    print(f"✅ Arquivo PDF gerado com sucesso em: {caminho_arquivo}")

if __name__ == "__main__":
    gerar_contrato_sintetico_pdf()