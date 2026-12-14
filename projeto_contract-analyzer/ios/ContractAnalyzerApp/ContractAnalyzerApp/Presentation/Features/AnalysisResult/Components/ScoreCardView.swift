//
//  ScoreCardView.swift
//  Analyzer
//
//  Created by Leandro Carvalho on 28/09/26.
//

import SwiftUI

public struct ScoreCardView: View {
    public let score: Double
    public let statusGeral: String

    private var scoreColor: Color {
        switch score {
        case 8.0...10.0: return .green
        case 5.0..<8.0: return .orange
        default: return .red
        }
    }

    public init(score: Double, statusGeral: String) {
        self.score = score
        self.statusGeral = statusGeral
    }

    public var body: some View {
        VStack(spacing: 12) {
            Text("SCORE DE REGULARIDADE")
                .font(.caption)
                .bold()
                .foregroundColor(.secondary)

            HStack(alignment: .firstTextBaseline, spacing: 4) {
                Text(String(format: "%.1f", score))
                    .font(.system(size: 48, weight: .bold, design: .rounded))
                    .foregroundColor(scoreColor)
                Text("%")
                    .font(.headline)
                    .foregroundColor(.secondary)
            }

            Text(statusGeral)
                .font(.subheadline.bold())
                .padding(.horizontal, 12)
                .padding(.vertical, 6)
                .background(scoreColor.opacity(0.15))
                .foregroundColor(scoreColor)
                .cornerRadius(20)
        }
        .frame(maxWidth: .infinity)
        .padding()
        .background(Color(uiColor: .secondarySystemGroupedBackground))
        .cornerRadius(16)
    }
}
