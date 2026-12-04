import fs from "node:fs/promises";
import pdf from "pdf-parse";

export interface PdfExtractionResult {
  rawText: string;
  cleanedText: string;
  totalPages: number;
  totalCharacters: number;
}

export const cleanExtractedText = (text: string): string => {
  return text
    .replace(/\r\n/g, "\n")
    .replace(/\r/g, "\n")
    .replace(/[ \t]+/g, " ")
    .replace(/ *\n */g, "\n")
    .replace(/\n{3,}/g, "\n\n")
    .trim();
};

export const extractPdfText = async (
  filePath: string
): Promise<PdfExtractionResult> => {
  const pdfBuffer = await fs.readFile(filePath);

  const pdfData = await pdf(pdfBuffer);

  const rawText = pdfData.text;
  const cleanedText = cleanExtractedText(rawText);

  return {
    rawText,
    cleanedText,
    totalPages: pdfData.numpages,
    totalCharacters: cleanedText.length
  };
};