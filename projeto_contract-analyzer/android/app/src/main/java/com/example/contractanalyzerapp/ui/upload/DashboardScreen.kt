package com.example.contractanalyzerapp.ui.dashboard

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material.Button
import androidx.compose.material.ButtonDefaults
import androidx.compose.material.Card
import androidx.compose.material.Divider
import androidx.compose.material.Icon
import androidx.compose.material.IconButton
import androidx.compose.material.MaterialTheme
import androidx.compose.material.OutlinedButton
import androidx.compose.material.OutlinedTextField
import androidx.compose.material.Scaffold
import androidx.compose.material.Text
import androidx.compose.material.TopAppBar
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ArrowBack
import androidx.compose.material.icons.filled.CheckCircle
import androidx.compose.material.icons.filled.Close
import androidx.compose.material.icons.filled.Search
import androidx.compose.material.icons.filled.Warning
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.example.contractanalyzerapp.domain.model.ContractAnalysisResult
import com.example.contractanalyzerapp.domain.model.DataContract
import com.example.contractanalyzerapp.domain.model.EvaluationClause
import com.example.contractanalyzerapp.domain.model.SummaryScore
import java.text.NumberFormat
import java.util.Locale

@Composable
fun DashboardScreen(
    result: ContractAnalysisResult,
    onBackToUpload: () -> Unit,
    viewModel: DashboardViewModel = DashboardViewModel(result)
) {
    val searchText by viewModel.searchText.collectAsState()
    val selectedFilter by viewModel.selectedFilter.collectAsState()
    val filteredClauses by viewModel.filteredClauses.collectAsState()

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("Relatório de Análise", fontWeight = FontWeight.SemiBold) },
                navigationIcon = {
                    IconButton(onClick = onBackToUpload) {
                        Icon(
                            imageVector = Icons.Default.ArrowBack,
                            contentDescription = "Voltar"
                        )
                    }
                }
            )
        }
    ) { paddingValues ->
        LazyColumn(
            modifier = Modifier
                .fillMaxSize()
                .padding(paddingValues),
            contentPadding = PaddingValues(16.dp),
            verticalArrangement = Arrangement.spacedBy(16.dp)
        ) {
            item {
                SummaryCard(resume = result.resume)
            }

            item {
                ExtractedDataCard(data = result.extractedData)
            }

            item {
                ClausesFilterHeader(
                    searchText = searchText,
                    selectedFilter = selectedFilter,
                    onSearchChange = viewModel::onSearchTextChange,
                    onFilterChange = viewModel::onFilterChange
                )
            }

            if (filteredClauses.isEmpty()) {
                item {
                    Card(
                        modifier = Modifier.fillMaxWidth(),
                        elevation = 2.dp
                    ) {
                        Text(
                            text = "Nenhuma cláusula encontrada para o filtro atual.",
                            style = MaterialTheme.typography.body2,
                            color = MaterialTheme.colors.onSurface.copy(alpha = 0.7f),
                            modifier = Modifier.padding(16.dp)
                        )
                    }
                }
            } else {
                items(
                    items = filteredClauses,
                    key = { it.clauseName + it.simpleJustification.hashCode() }
                ) { clause ->
                    ClauseAuditCard(clause = clause)
                }
            }
        }
    }
}

@Composable
private fun SummaryCard(resume: SummaryScore) {
    val scoreColor = when {
        resume.reliabilityScore >= 90.0 -> Color(0xFF1B5E20)
        resume.reliabilityScore >= 70.0 -> Color(0xFF2E7D32)
        resume.reliabilityScore >= 50.0 -> Color(0xFFE65100)
        else -> Color(0xFFC62828)
    }

    Card(
        modifier = Modifier.fillMaxWidth(),
        elevation = 4.dp
    ) {
        Column(
            modifier = Modifier.padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp)
        ) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Column {
                    Text(
                        text = "Score de Confiabilidade",
                        style = MaterialTheme.typography.caption,
                        color = MaterialTheme.colors.onSurface.copy(alpha = 0.7f)
                    )
                    Text(
                        text = "${String.format(Locale("pt", "BR"), "%.1f", resume.reliabilityScore)}%",
                        style = MaterialTheme.typography.h5,
                        fontWeight = FontWeight.Bold,
                        color = scoreColor
                    )
                }

                Card(
                    backgroundColor = scoreColor.copy(alpha = 0.12f),
                    elevation = 0.dp
                ) {
                    Text(
                        text = resume.statusGeral,
                        style = MaterialTheme.typography.body2,
                        fontWeight = FontWeight.SemiBold,
                        color = scoreColor,
                        modifier = Modifier.padding(horizontal = 12.dp, vertical = 6.dp)
                    )
                }
            }

            Divider()

            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                MetricItem(label = "Analisadas", value = resume.totalClausesAnalyzed.toString())
                MetricItem(label = "Conformes", value = resume.totalCompliant.toString())
                MetricItem(label = "Irregulares", value = resume.totalNonCompliant.toString())
            }
        }
    }
}

@Composable
private fun MetricItem(label: String, value: String) {
    Column(horizontalAlignment = Alignment.CenterHorizontally) {
        Text(
            text = value,
            style = MaterialTheme.typography.subtitle1,
            fontWeight = FontWeight.Bold
        )
        Text(
            text = label,
            style = MaterialTheme.typography.caption,
            color = MaterialTheme.colors.onSurface.copy(alpha = 0.7f)
        )
    }
}

@Composable
private fun ExtractedDataCard(data: DataContract) {
    val currencyFormatter = NumberFormat.getCurrencyInstance(Locale("pt", "BR"))

    Card(
        modifier = Modifier.fillMaxWidth(),
        elevation = 3.dp
    ) {
        Column(
            modifier = Modifier.padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(8.dp)
        ) {
            Text(
                text = "Dados Extraídos do Contrato",
                style = MaterialTheme.typography.subtitle1,
                fontWeight = FontWeight.SemiBold
            )
            Divider()

            DataRow("Locador", data.landlordName ?: "Não identificado")
            DataRow("Locatário", data.tenantName ?: "Não identificado")
            DataRow("Imóvel", data.propertyAddress ?: "Não identificado")
            DataRow(
                "Aluguel",
                data.rentAmount?.let { currencyFormatter.format(it) } ?: "Não informado"
            )
            DataRow(
                "Condomínio",
                data.condoFee?.let { currencyFormatter.format(it) } ?: "Não informado"
            )
            DataRow(
                "IPTU",
                data.propertyTax?.let { currencyFormatter.format(it) } ?: "Não informado"
            )
            DataRow(
                "Prazo",
                data.termInMonths?.let { "$it meses" } ?: "Não informado"
            )
            DataRow("Garantia", data.securityType ?: "Não informada")
            DataRow("Índice de reajuste", data.adjustmentIndex ?: "Não informado")
            DataRow("Fundo de reserva", data.reserveFundClause ?: "Não especificado")
            DataRow("Reformas", data.reformsClause ?: "Não especificado")
            DataRow("Multa rescisão", data.terminationPenaltyClause ?: "Não especificado")
        }
    }
}

@Composable
private fun DataRow(label: String, value: String) {
    Row(
        modifier = Modifier.fillMaxWidth(),
        horizontalArrangement = Arrangement.SpaceBetween
    ) {
        Text(
            text = "$label:",
            style = MaterialTheme.typography.body2,
            fontWeight = FontWeight.Medium,
            color = MaterialTheme.colors.onSurface.copy(alpha = 0.75f),
            modifier = Modifier.weight(0.4f)
        )
        Text(
            text = value,
            style = MaterialTheme.typography.body2,
            modifier = Modifier.weight(0.6f)
        )
    }
}

@Composable
private fun ClausesFilterHeader(
    searchText: String,
    selectedFilter: StatusFilter,
    onSearchChange: (String) -> Unit,
    onFilterChange: (StatusFilter) -> Unit
) {
    Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
        Text(
            text = "Auditoria de Cláusulas",
            style = MaterialTheme.typography.subtitle1,
            fontWeight = FontWeight.SemiBold
        )

        OutlinedTextField(
            value = searchText,
            onValueChange = onSearchChange,
            modifier = Modifier.fillMaxWidth(),
            singleLine = true,
            placeholder = { Text("Buscar cláusula, lei ou justificativa...") },
            leadingIcon = {
                Icon(imageVector = Icons.Default.Search, contentDescription = "Buscar")
            },
            trailingIcon = {
                if (searchText.isNotEmpty()) {
                    IconButton(onClick = { onSearchChange("") }) {
                        Icon(imageVector = Icons.Default.Close, contentDescription = "Limpar busca")
                    }
                }
            }
        )

        Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.spacedBy(8.dp)
        ) {
            StatusFilter.values().forEach { filter ->
                val isSelected = selectedFilter == filter
                if (isSelected) {
                    Button(
                        onClick = { onFilterChange(filter) },
                        modifier = Modifier.weight(1f),
                        contentPadding = PaddingValues(horizontal = 6.dp, vertical = 8.dp)
                    ) {
                        Text(text = filter.label, maxLines = 1, style = MaterialTheme.typography.caption)
                    }
                } else {
                    OutlinedButton(
                        onClick = { onFilterChange(filter) },
                        modifier = Modifier.weight(1f),
                        colors = ButtonDefaults.outlinedButtonColors(contentColor = MaterialTheme.colors.onSurface),
                        contentPadding = PaddingValues(horizontal = 6.dp, vertical = 8.dp)
                    ) {
                        Text(text = filter.label, maxLines = 1, style = MaterialTheme.typography.caption)
                    }
                }
            }
        }
    }
}

@Composable
private fun ClauseAuditCard(clause: EvaluationClause) {
    val statusColor = if (clause.isConforme) Color(0xFF2E7D32) else Color(0xFFC62828)
    val statusIcon = if (clause.isConforme) Icons.Default.CheckCircle else Icons.Default.Warning

    Card(
        modifier = Modifier.fillMaxWidth(),
        elevation = 2.dp
    ) {
        Column(
            modifier = Modifier.padding(14.dp),
            verticalArrangement = Arrangement.spacedBy(8.dp)
        ) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Row(
                    verticalAlignment = Alignment.CenterVertically,
                    modifier = Modifier.weight(1f)
                ) {
                    Icon(
                        imageVector = statusIcon,
                        contentDescription = clause.status,
                        tint = statusColor,
                        modifier = Modifier.size(20.dp)
                    )
                    Spacer(modifier = Modifier.width(8.dp))
                    Text(
                        text = clause.clauseName,
                        style = MaterialTheme.typography.subtitle2,
                        fontWeight = FontWeight.SemiBold
                    )
                }

                Spacer(modifier = Modifier.width(8.dp))
                Text(
                    text = "${String.format(Locale("pt", "BR"), "%.1f", clause.point)} pts",
                    style = MaterialTheme.typography.caption,
                    fontWeight = FontWeight.Bold,
                    color = statusColor
                )
            }

            Text(
                text = clause.simpleJustification,
                style = MaterialTheme.typography.body2
            )

            clause.legalBasis?.takeIf { it.isNotBlank() }?.let { basis ->
                Text(
                    text = "Base legal: $basis",
                    style = MaterialTheme.typography.caption,
                    color = MaterialTheme.colors.onSurface.copy(alpha = 0.75f)
                )
            }
        }
    }
}