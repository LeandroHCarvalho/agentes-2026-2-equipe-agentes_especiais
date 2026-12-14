document.getElementById('upload-form').addEventListener('submit', async (e) => {
  e.preventDefault();

  const fileInput = document.getElementById('pdf-input');
  const submitBtn = document.getElementById('submit-btn');
  const loading = document.getElementById('loading');
  const resultSection = document.getElementById('result-section');
  const telemetriaContainer = document.getElementById('telemetria-container');
  const resumoContainer = document.getElementById('resumo-container');
  const dadosContainer = document.getElementById('dados-extraidos-container');
  const auditoriasContainer = document.getElementById('auditorias-container');

  if (!fileInput.files[0]) return;

  const formData = new FormData();
  formData.append('file', fileInput.files[0]);

  submitBtn.disabled = true;
  loading.classList.remove('hidden');
  resultSection.classList.add('hidden');

  try {
    const response = await fetch('http://localhost:8000/analisar-contrato', {
      method: 'POST',
      body: formData,
    });

    if (!response.ok) {
      throw new Error(`Erro na requisição: ${response.statusText}`);
    }

    const data = await response.json();

    const tokensHeader = response.headers.get('X-LLM-Total-Tokens');
    const modeloHeader = response.headers.get('X-LLM-Model-Used');
    const latenciaHeader = response.headers.get('X-Endpoint-Latency-Ms');

    const totalTokens =
      tokensHeader !== null && tokensHeader !== ''
        ? Number(tokensHeader)
        : (data.total_tokens ?? data.resumo?.total_tokens ?? null);

    renderTelemetria(
      {
        totalTokens,
        modelo: modeloHeader || data.modelo_utilizado || null,
        latenciaMs: latenciaHeader ? Number(latenciaHeader) : null,
      },
      telemetriaContainer
    );

    // Renderiza o Dashboard com os dados do Postman/Backend
    renderResumoMetrics(data.resumo, resumoContainer);
    renderDadosExtraidos(data.dados_extraidos, dadosContainer);
    renderAuditorias(data.auditorias, auditoriasContainer);

    resultSection.classList.remove('hidden');
  } catch (error) {
    alert(`Ocorreu um erro: ${error.message}`);
  } finally {
    submitBtn.disabled = false;
    loading.classList.add('hidden');
  }
});

function renderTelemetria({ totalTokens, modelo, latenciaMs }, container) {
  if (!container) return;

  const tokensFormatados =
    typeof totalTokens === 'number' && !Number.isNaN(totalTokens)
      ? `${totalTokens.toLocaleString('pt-BR')} tokens`
      : 'Não informado pelo servidor';

  const metaExtras = [
    modelo ? `Modelo: <strong>${modelo}</strong>` : null,
    typeof latenciaMs === 'number' && !Number.isNaN(latenciaMs)
      ? `Tempo: <strong>${(latenciaMs / 1000).toFixed(2)}s</strong>`
      : null,
  ]
    .filter(Boolean)
    .join(' • ');

  container.innerHTML = `
    <div class="telemetry-bar">
      <div class="telemetry-item">
        <span class="telemetry-label">Tokens Utilizados</span>
        <strong class="telemetry-value">${tokensFormatados}</strong>
      </div>
      ${metaExtras ? `<div class="telemetry-meta">${metaExtras}</div>` : ''}
    </div>
  `;
}

// Renderiza os Cards de Métrica Geral (Score + Estatísticas)
function renderResumoMetrics(resumo, container) {
  if (!resumo) return;

  const score = resumo.score_confiabilidade ?? 0;

  let classeRisco = 'risco-baixo';
  let textoRisco = 'Contrato Seguro - Baixo Risco';

  if (score < 50) {
    classeRisco = 'risco-alto';
    textoRisco = 'Contrato Crítico - Alto Risco de Inconformidades';
  } else if (score < 80) {
    classeRisco = 'risco-medio';
    textoRisco = 'Atenção - Requer Revisão das Cláusulas';
  }

  container.innerHTML = `
    <div class="metrics-grid">
      <div class="score-card ${classeRisco}">
        <div class="score-info">
          <h3>Índice de Confiabilidade</h3>
          <p>${textoRisco}</p>
        </div>
        <div class="score-badge-number">${score}%</div>
      </div>
      
      <div class="summary-stats">
        <div class="stat-box">
          <span class="stat-number">${resumo.total_clausulas_analisadas ?? 0}</span>
          <span class="stat-label">Analisadas</span>
        </div>
        <div class="stat-box success">
          <span class="stat-number">${resumo.total_conformes ?? 0}</span>
          <span class="stat-label">Conformes</span>
        </div>
        <div class="stat-box danger">
          <span class="stat-number">${resumo.total_nao_conformes ?? 0}</span>
          <span class="stat-label">Não Conformes</span>
        </div>
      </div>
    </div>
  `;
}

function renderDadosExtraidos(dados, container) {
  if (!dados) return;

  const formataMoeda = (valor) => 
    valor ? `R$ ${Number(valor).toLocaleString('pt-BR', { minimumFractionDigits: 2 })}` : 'N/A';

  container.innerHTML = `
    <h3 class="section-title">Resumo do Contrato</h3>
    <div class="grid-details">
      <div class="detail-card">
        <span>Locador</span>
        <strong>${dados.locador_nome || 'N/A'}</strong>
      </div>
      <div class="detail-card">
        <span>Locatário</span>
        <strong>${dados.locatario_nome || 'N/A'}</strong>
      </div>
      <div class="detail-card">
        <span>Endereço do Imóvel</span>
        <strong>${dados.endereco_imovel || 'N/A'}</strong>
      </div>
      <div class="detail-card">
        <span>Aluguel</span>
        <strong>${formataMoeda(dados.valor_aluguel)}</strong>
      </div>
      <div class="detail-card">
        <span>Condomínio</span>
        <strong>${formataMoeda(dados.valor_condominio)}</strong>
      </div>
      <div class="detail-card">
        <span>IPTU</span>
        <strong>${formataMoeda(dados.valor_iptu)}</strong>
      </div>
      <div class="detail-card">
        <span>Prazo</span>
        <strong>${dados.prazo_meses ? dados.prazo_meses + ' meses' : 'N/A'}</strong>
      </div>
      <div class="detail-card">
        <span>Garantia</span>
        <strong>${dados.tipo_garantia || 'N/A'}</strong>
      </div>
    </div>
  `;
}

function renderAuditorias(auditorias, container) {
  if (!auditorias || auditorias.length === 0) return;

  const htmlCards = auditorias.map(item => {
    const isNaoConforme = item.status === 'Não Conforme';
    const statusClass = isNaoConforme ? 'nao-conforme' : 'conforme';

    return `
      <div class="audit-card ${statusClass}">
        <div class="audit-header">
          <h4>${item.clausula_nome}</h4>
          <span class="status-badge ${statusClass}">${item.status}</span>
        </div>
        <div class="audit-body">
          <p><strong>Análise:</strong> ${item.justificativa_simples}</p>
          ${item.fundamento_legal ? `<p class="legal-basis">⚖️ <strong>Base Legal:</strong> ${item.fundamento_legal}</p>` : ''}
        </div>
      </div>
    `;
  }).join('');

  container.innerHTML = `
    <h3 class="section-title">Auditoria de Cláusulas</h3>
    ${htmlCards}
  `;
}