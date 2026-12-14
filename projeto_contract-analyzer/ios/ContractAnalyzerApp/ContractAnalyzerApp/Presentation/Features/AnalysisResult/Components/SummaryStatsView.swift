//
//  SummaryStatsView.swift
//  Analyzer
//
//  Created by Leandro Carvalho on 28/09/26.
//

import SwiftUI

public struct SummaryStatsView: View {
    let resume: SummaryScore

    init(resume: SummaryScore) {
        self.resume = resume
    }

    public var body: some View {
        HStack(spacing: 8) {
            StatBoxView(title: "Analisadas", value: "\(resume.totalClausesAnalyzed)", color: .primary)
            StatBoxView(title: "Conformes", value: "\(resume.totalCompliant)", color: .green)
            StatBoxView(title: "Irregulares", value: "\(resume.totalNonCompliant)", color: .red)
        }
    }
}
