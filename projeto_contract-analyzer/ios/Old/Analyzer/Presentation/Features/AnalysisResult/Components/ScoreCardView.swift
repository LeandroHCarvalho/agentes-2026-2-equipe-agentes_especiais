//
//  ScoreCardView.swift
//  Analyzer
//
//  Created by Leandro Carvalho on 28/09/26.
//

import SwiftUI

struct ScoreCardView: View {
    let score: Double
    
    var riskColor: Color {
        if score >= 80 { return .green }
        if score >= 50 { return .orange }
        return .red
    }
    
    var riskText: String {
        if score >= 80 { return "Baixo Risco" }
        if score >= 50 { return "Risco Médio" }
        return "Alto Risco"
    }
    
    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            Text("CONFIABILIDADE")
                .font(.caption2.bold())
                .foregroundColor(.white.opacity(0.8))
            
            Text(String(format: "%.1f%%", score))
                .font(.system(size: 32, weight: .black, design: .rounded))
                .foregroundColor(.white)
            
            Text(riskText)
                .font(.caption.bold())
                .padding(.horizontal, 8)
                .padding(.vertical, 4)
                .background(Color.white.opacity(0.25))
                .cornerRadius(6)
                .foregroundColor(.white)
        }
        .padding()
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(riskColor)
        .cornerRadius(12)
    }
}

//#Preview {
//    ScoreCardView()
//}
