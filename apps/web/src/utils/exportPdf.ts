import jsPDF from "jspdf";
import type { Insights, TranscriptSegment } from "../types";

interface ExportData {
  filename: string;
  language: string;
  created_at: string;
  insights?: Insights;
  transcript?: TranscriptSegment[];
}

// Format seconds to MM:SS
function formatTimestamp(seconds: number): string {
  const mins = Math.floor(seconds / 60);
  const secs = Math.floor(seconds % 60);
  return `${mins.toString().padStart(2, "0")}:${secs.toString().padStart(2, "0")}`;
}

// Format date to readable string
function formatDate(dateString: string): string {
  const date = new Date(dateString);
  return date.toLocaleString("en-US", {
    month: "long",
    day: "numeric",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

export async function exportRunAsPdf(data: ExportData): Promise<void> {
  const doc = new jsPDF({
    orientation: "portrait",
    unit: "mm",
    format: "a4",
  });

  const pageWidth = doc.internal.pageSize.getWidth();
  const pageHeight = doc.internal.pageSize.getHeight();
  const margin = 20;
  const maxWidth = pageWidth - 2 * margin;
  let yPosition = margin;

  // Helper function to add page if needed
  const checkAddPage = (requiredSpace: number = 20) => {
    if (yPosition + requiredSpace > pageHeight - margin) {
      doc.addPage();
      yPosition = margin;
      return true;
    }
    return false;
  };

  // Helper function to add text with word wrap
  const addText = (
    text: string,
    x: number,
    fontSize: number = 11,
    maxWidth: number = maxWidth,
    fontStyle: "normal" | "bold" = "normal"
  ) => {
    doc.setFontSize(fontSize);
    doc.setFont("helvetica", fontStyle);
    const lines = doc.splitTextToSize(text, maxWidth);
    
    for (const line of lines) {
      checkAddPage();
      doc.text(line, x, yPosition);
      yPosition += fontSize * 0.5;
    }
  };

  // ===========================
  // HEADER SECTION
  // ===========================
  
  // Title
  doc.setFillColor(123, 92, 243); // Purple color
  doc.rect(0, 0, pageWidth, 45, "F");
  
  doc.setTextColor(255, 255, 255);
  doc.setFontSize(24);
  doc.setFont("helvetica", "bold");
  doc.text("LIRA Interview Report", pageWidth / 2, 15, { align: "center" });
  
  doc.setFontSize(12);
  doc.setFont("helvetica", "normal");
  doc.text(
    "Language Intelligence for Recruiter Assessment",
    pageWidth / 2,
    23,
    { align: "center" }
  );

  // Report metadata
  doc.setFontSize(10);
  doc.text(`File: ${data.filename}`, pageWidth / 2, 30, { align: "center" });
  doc.text(`Date: ${formatDate(data.created_at)}`, pageWidth / 2, 35, {
    align: "center",
  });
  doc.text(
    `Language: ${data.language === "en" ? "English" : "Español"}`,
    pageWidth / 2,
    40,
    { align: "center" }
  );

  yPosition = 55;
  doc.setTextColor(0, 0, 0); // Reset to black

  if (!data.insights) {
    addText("No insights available for this run.", margin, 11);
    doc.save(`${data.filename.replace(/\.[^/.]+$/, "")}_report.pdf`);
    return;
  }

  const insights = data.insights;

  // ===========================
  // AI SCORECARD SECTION
  // ===========================
  if (insights.ai_scorecard) {
    checkAddPage(30);
    doc.setFontSize(16);
    doc.setFont("helvetica", "bold");
    doc.setTextColor(123, 92, 243);
    doc.text("AI Scorecard", margin, yPosition);
    yPosition += 8;

    doc.setTextColor(0, 0, 0);
    doc.setFontSize(9);
    doc.setFont("helvetica", "italic");
    const disclaimerLines = doc.splitTextToSize(
      "AI-generated assessment based on interview transcript. Scores are estimates (0-100).",
      maxWidth
    );
    for (const line of disclaimerLines) {
      checkAddPage();
      doc.text(line, margin, yPosition);
      yPosition += 4;
    }
    yPosition += 5;

    const scorecard = insights.ai_scorecard;
    const dimensions = [
      { key: "communication_clarity", label: "Communication Clarity", icon: "💬" },
      { key: "technical_depth", label: "Technical Depth", icon: "🔧" },
      { key: "confidence_level", label: "Confidence Level", icon: "💪" },
      { key: "seniority_indicator", label: "Seniority Indicator", icon: "📊" },
      { key: "cultural_alignment", label: "Cultural Alignment", icon: "🤝" },
      { key: "soft_skills", label: "Soft Skills", icon: "✨" },
    ];

    doc.setFont("helvetica", "normal");
    doc.setFontSize(11);

    for (const dim of dimensions) {
      const dimension = scorecard[dim.key as keyof typeof scorecard];
      if (!dimension) continue;

      checkAddPage(20);
      
      // Dimension name and score
      doc.setFont("helvetica", "bold");
      doc.text(`${dim.icon} ${dim.label}`, margin, yPosition);
      
      // Score with color
      const score = dimension.score;
      if (score >= 80) {
        doc.setTextColor(34, 197, 94); // Green
      } else if (score >= 60) {
        doc.setTextColor(59, 130, 246); // Blue
      } else if (score >= 40) {
        doc.setTextColor(245, 158, 11); // Orange
      } else {
        doc.setTextColor(239, 68, 68); // Red
      }
      
      doc.setFontSize(14);
      doc.text(`${score}/100`, maxWidth + margin - 30, yPosition);
      yPosition += 6;

      // Reset color
      doc.setTextColor(0, 0, 0);
      doc.setFontSize(11);
      doc.setFont("helvetica", "normal");

      // Explanation
      const explainLines = doc.splitTextToSize(dimension.explanation, maxWidth - 5);
      for (const line of explainLines) {
        checkAddPage();
        doc.text(line, margin + 5, yPosition);
        yPosition += 5;
      }

      yPosition += 3;
    }

    yPosition += 5;
  }

  // ===========================
  // SUMMARY SECTION
  // ===========================
  checkAddPage(30);
  doc.setFontSize(16);
  doc.setFont("helvetica", "bold");
  doc.setTextColor(123, 92, 243);
  doc.text("Summary", margin, yPosition);
  yPosition += 8;

  doc.setTextColor(0, 0, 0);
  doc.setFontSize(11);
  doc.setFont("helvetica", "normal");

  if (insights.summary?.paragraph) {
    const paragraphLines = doc.splitTextToSize(
      insights.summary.paragraph,
      maxWidth
    );
    for (const line of paragraphLines) {
      checkAddPage();
      doc.text(line, margin, yPosition);
      yPosition += 5;
    }
    yPosition += 3;
  }

  if (insights.summary?.bullets && insights.summary.bullets.length > 0) {
    insights.summary.bullets.forEach((bullet) => {
      checkAddPage();
      doc.circle(margin + 2, yPosition - 1, 0.8, "F");
      const bulletLines = doc.splitTextToSize(bullet, maxWidth - 6);
      let isFirstLine = true;
      for (const line of bulletLines) {
        if (!isFirstLine) {
          checkAddPage();
        }
        doc.text(line, margin + 6, yPosition);
        yPosition += 5;
        isFirstLine = false;
      }
    });
  }

  yPosition += 5;

  // ===========================
  // CHAPTERS SECTION
  // ===========================
  if (insights.chapters && insights.chapters.length > 0) {
    checkAddPage(30);
    doc.setFontSize(16);
    doc.setFont("helvetica", "bold");
    doc.setTextColor(123, 92, 243);
    doc.text("Chapters", margin, yPosition);
    yPosition += 8;

    doc.setTextColor(0, 0, 0);
    doc.setFontSize(11);

    insights.chapters.forEach((chapter, index) => {
      checkAddPage(15);
      doc.setFont("helvetica", "bold");
      doc.text(
        `${index + 1}. ${chapter.title}`,
        margin,
        yPosition
      );
      yPosition += 5;

      doc.setFont("helvetica", "normal");
      doc.setFontSize(9);
      doc.setTextColor(100, 100, 100);
      doc.text(`[${formatTimestamp(chapter.t_start)}]`, margin + 5, yPosition);
      yPosition += 5;
      doc.setTextColor(0, 0, 0);
      doc.setFontSize(11);

      yPosition += 3;
    });

    yPosition += 5;
  }

  // ===========================
  // TECHNOLOGIES SECTION
  // ===========================
  if (insights.technologies && insights.technologies.length > 0) {
    checkAddPage(30);
    doc.setFontSize(16);
    doc.setFont("helvetica", "bold");
    doc.setTextColor(123, 92, 243);
    doc.text("Technologies Mentioned", margin, yPosition);
    yPosition += 8;

    doc.setTextColor(0, 0, 0);
    doc.setFontSize(11);

    insights.technologies.forEach((tech) => {
      checkAddPage(15);
      doc.setFont("helvetica", "bold");
      doc.text(`• ${tech.name}`, margin, yPosition);
      yPosition += 5;

      if (tech.snippet) {
        doc.setFont("helvetica", "italic");
        doc.setFontSize(9);
        doc.setTextColor(80, 80, 80);
        const snippetLines = doc.splitTextToSize(`"${tech.snippet}"`, maxWidth - 6);
        for (const line of snippetLines) {
          checkAddPage();
          doc.text(line, margin + 5, yPosition);
          yPosition += 4;
        }
        doc.setTextColor(0, 0, 0);
        doc.setFontSize(11);
      }

      if (tech.timestamps && tech.timestamps.length > 0) {
        doc.setFont("helvetica", "normal");
        doc.setFontSize(9);
        doc.setTextColor(100, 100, 100);
        const timestamps = tech.timestamps
          .map((t) => formatTimestamp(t))
          .join(", ");
        doc.text(`Times: ${timestamps}`, margin + 5, yPosition);
        yPosition += 5;
        doc.setTextColor(0, 0, 0);
        doc.setFontSize(11);
      }

      yPosition += 3;
    });

    yPosition += 5;
  }

  // ===========================
  // KEY MOMENTS SECTION
  // ===========================
  if (insights.key_moments && insights.key_moments.length > 0) {
    checkAddPage(30);
    doc.setFontSize(16);
    doc.setFont("helvetica", "bold");
    doc.setTextColor(123, 92, 243);
    doc.text("Key Moments", margin, yPosition);
    yPosition += 8;

    doc.setTextColor(0, 0, 0);
    doc.setFontSize(11);

    insights.key_moments.forEach((moment) => {
      checkAddPage(15);
      doc.setFont("helvetica", "bold");
      doc.text(
        `${moment.label} [${formatTimestamp(moment.t_start)}]`,
        margin,
        yPosition
      );
      yPosition += 5;

      doc.setFont("helvetica", "normal");
      const reasonLines = doc.splitTextToSize(moment.reason, maxWidth - 5);
      for (const line of reasonLines) {
        checkAddPage();
        doc.text(line, margin + 5, yPosition);
        yPosition += 5;
      }

      yPosition += 3;
    });

    yPosition += 5;
  }

  // ===========================
  // RECRUITER SIGNALS SECTION
  // ===========================
  if (insights.recruiter_signals && insights.recruiter_signals.length > 0) {
    checkAddPage(30);
    doc.setFontSize(16);
    doc.setFont("helvetica", "bold");
    doc.setTextColor(123, 92, 243);
    doc.text("Recruiter Signals", margin, yPosition);
    yPosition += 8;

    doc.setFontSize(11);

    insights.recruiter_signals.forEach((signal) => {
      checkAddPage(15);
      
      // Signal badge
      let badgeColor: [number, number, number] = [156, 163, 175]; // neutral gray
      if (signal.signal === "positive") {
        badgeColor = [34, 197, 94]; // green
      } else if (signal.signal === "negative") {
        badgeColor = [239, 68, 68]; // red
      } else if (signal.signal === "neutral") {
        badgeColor = [255, 193, 7]; // yellow
      }

      doc.setFillColor(...badgeColor);
      doc.setTextColor(255, 255, 255);
      doc.setFont("helvetica", "bold");
      doc.setFontSize(9);
      const badgeText = signal.signal.toUpperCase();
      const badgeWidth = doc.getTextWidth(badgeText) + 4;
      doc.roundedRect(margin, yPosition - 3, badgeWidth, 5, 1, 1, "F");
      doc.text(badgeText, margin + 2, yPosition);
      
      doc.setTextColor(0, 0, 0);
      doc.setFontSize(9);
      doc.setFont("helvetica", "normal");
      doc.text(
        `[${formatTimestamp(signal.t_start)}]`,
        margin + badgeWidth + 3,
        yPosition
      );
      yPosition += 7;

      doc.setFontSize(11);
      doc.setFont("helvetica", "italic");
      const quoteLines = doc.splitTextToSize(`"${signal.quote}"`, maxWidth - 5);
      for (const line of quoteLines) {
        checkAddPage();
        doc.text(line, margin + 5, yPosition);
        yPosition += 5;
      }
      doc.setFont("helvetica", "normal");

      yPosition += 3;
    });

    yPosition += 5;
  }

  // ===========================
  // QUESTIONS ASKED SECTION
  // ===========================
  if (insights.questions && insights.questions.length > 0) {
    checkAddPage(30);
    doc.setFontSize(16);
    doc.setFont("helvetica", "bold");
    doc.setTextColor(123, 92, 243);
    doc.text("Questions Asked", margin, yPosition);
    yPosition += 8;

    doc.setTextColor(0, 0, 0);
    doc.setFontSize(11);
    doc.setFont("helvetica", "normal");

    insights.questions.forEach((q, index) => {
      checkAddPage(10);
      doc.setTextColor(100, 100, 100);
      doc.setFontSize(9);
      doc.text(`[${formatTimestamp(q.t_start)}]`, margin, yPosition);
      
      doc.setTextColor(0, 0, 0);
      doc.setFontSize(11);
      const questionLines = doc.splitTextToSize(
        `${index + 1}. ${q.question}`,
        maxWidth - 20
      );
      for (const line of questionLines) {
        checkAddPage();
        doc.text(line, margin + 18, yPosition);
        yPosition += 5;
      }

      yPosition += 2;
    });

    yPosition += 5;
  }

  // ===========================
  // TRANSCRIPT SECTION (OPTIONAL)
  // ===========================
  if (data.transcript && data.transcript.length > 0) {
    checkAddPage(30);
    doc.setFontSize(16);
    doc.setFont("helvetica", "bold");
    doc.setTextColor(123, 92, 243);
    doc.text("Full Transcript", margin, yPosition);
    yPosition += 8;

    doc.setTextColor(0, 0, 0);
    doc.setFontSize(9);
    doc.setFont("helvetica", "normal");

    data.transcript.forEach((segment) => {
      checkAddPage(15);
      
      // Speaker and timestamp
      doc.setFont("helvetica", "bold");
      doc.setTextColor(123, 92, 243);
      doc.text(
        `${segment.speaker} [${formatTimestamp(segment.t_start)}]`,
        margin,
        yPosition
      );
      yPosition += 4;

      // Text
      doc.setFont("helvetica", "normal");
      doc.setTextColor(0, 0, 0);
      const textLines = doc.splitTextToSize(segment.text, maxWidth - 5);
      for (const line of textLines) {
        checkAddPage();
        doc.text(line, margin + 5, yPosition);
        yPosition += 4;
      }

      yPosition += 3;
    });
  }

  // ===========================
  // FOOTER ON LAST PAGE
  // ===========================
  const totalPages = doc.getNumberOfPages();
  for (let i = 1; i <= totalPages; i++) {
    doc.setPage(i);
    doc.setFontSize(8);
    doc.setTextColor(150, 150, 150);
    doc.setFont("helvetica", "normal");
    doc.text(
      `Page ${i} of ${totalPages}`,
      pageWidth / 2,
      pageHeight - 10,
      { align: "center" }
    );
    doc.text(
      "Generated with LIRA — Hackathon Project by David Padilla",
      pageWidth / 2,
      pageHeight - 6,
      { align: "center" }
    );
  }

  // Save the PDF
  const filename = `${data.filename.replace(/\.[^/.]+$/, "")}_report.pdf`;
  doc.save(filename);
}

