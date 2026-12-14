//
//  AuditCardView.swift
//  Analyzer
//
//  Created by Leandro Carvalho on 28/09/26.
//

import SwiftUI

public struct AuditCardView: View {
    let item: EvaluationClause

    init(item: EvaluationClause) {
        self.item = item
    }

    public var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            HStack {
                Text(item.clauseName)
                    .font(.headline)
                Spacer()
                Text(item.status)
                    .font(.caption.bold())
                    .padding(.horizontal, 8)
                    .padding(.vertical, 4)
                    .background(item.isConforme ? Color.green.opacity(0.15) : Color.red.opacity(0.15))
                    .foregroundColor(item.isConforme ? .green : .red)
                    .cornerRadius(6)
            }

            Text(item.simpleJustification)
                .font(.subheadline)
                .foregroundColor(.secondary)

            if let basis = item.legalBasis, !basis.isEmpty {
                HStack(alignment: .top, spacing: 4) {
                    Text("⚖️ Base Legal:")
                        .font(.caption.bold())
                    Text(basis)
                        .font(.caption)
                }
                .padding(8)
                .background(Color(uiColor: .tertiarySystemGroupedBackground))
                .cornerRadius(6)
                .foregroundColor(.secondary)
            }
        }
        .padding()
        .background(Color(uiColor: .secondarySystemGroupedBackground))
        .cornerRadius(12)
        .overlay(
            RoundedRectangle(cornerRadius: 12)
                .stroke(item.isConforme ? Color.green.opacity(0.3) : Color.red.opacity(0.3), lineWidth: 1)
        )
    }
}
