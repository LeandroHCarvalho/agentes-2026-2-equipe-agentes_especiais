package com.example.contractanalyzerapp.ui.dashboard

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.example.contractanalyzerapp.domain.model.ContractAnalysisResult
import com.example.contractanalyzerapp.domain.model.EvaluationClause
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.combine
import kotlinx.coroutines.flow.stateIn

enum class StatusFilter(val label: String) {
    ALL("Todas"),
    CONFORM("Conformes"),
    NON_CONFORM("Irregulares")
}

class DashboardViewModel(
    val result: ContractAnalysisResult
) : ViewModel() {

    private val _searchText = MutableStateFlow("")
    val searchText: StateFlow<String> = _searchText.asStateFlow()

    private val _selectedFilter = MutableStateFlow(StatusFilter.ALL)
    val selectedFilter: StateFlow<StatusFilter> = _selectedFilter.asStateFlow()

    val filteredClauses: StateFlow<List<EvaluationClause>> = combine(
        _searchText,
        _selectedFilter
    ) { query, filter ->
        result.audits.filter { clause ->
            val matchesQuery = query.isBlank() ||
                    clause.clauseName.contains(query, ignoreCase = true) ||
                    clause.simpleJustification.contains(query, ignoreCase = true) ||
                    (clause.legalBasis?.contains(query, ignoreCase = true) == true)

            val matchesFilter = when (filter) {
                StatusFilter.ALL -> true
                StatusFilter.CONFORM -> clause.isConforme
                StatusFilter.NON_CONFORM -> !clause.isConforme
            }

            matchesQuery && matchesFilter
        }
    }.stateIn(
        scope = viewModelScope,
        started = SharingStarted.WhileSubscribed(5_000),
        initialValue = result.audits
    )

    fun onSearchTextChange(newText: String) {
        _searchText.value = newText
    }

    fun onFilterChange(newFilter: StatusFilter) {
        _selectedFilter.value = newFilter
    }
}