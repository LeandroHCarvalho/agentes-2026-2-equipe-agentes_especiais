package com.example.contractanalyzerapp

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.material.MaterialTheme
import androidx.compose.material.Surface
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import com.example.contractanalyzerapp.domain.model.ContractAnalysisResult
import com.example.contractanalyzerapp.ui.dashboard.DashboardScreen
import com.example.contractanalyzerapp.ui.upload.UploadScreen

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            MaterialTheme {
                Surface(color = MaterialTheme.colors.background) {
                    var analysisResult by remember {
                        mutableStateOf<ContractAnalysisResult?>(null)
                    }

                    val currentResult = analysisResult
                    if (currentResult == null) {
                        UploadScreen(
                            onAnalysisSuccess = { result ->
                                analysisResult = result
                            }
                        )
                    } else {
                        DashboardScreen(
                            result = currentResult,
                            onBackToUpload = {
                                analysisResult = null
                            }
                        )
                    }
                }
            }
        }
    }
}