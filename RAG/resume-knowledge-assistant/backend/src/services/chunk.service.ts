export interface TextChunk {
  content: string;
  chunkIndex: number;
  startChar: number;
  endChar: number;
}

export const splitTextIntoChunks = (
  text: string,
  chunkSize = 1000,
  overlap = 150
): TextChunk[] => {
  if (chunkSize <= 0 || overlap < 0 || overlap >= chunkSize) {
    throw new Error("Invalid chunk size or overlap configuration");
  }

  const chunks: TextChunk[] = [];

  let start = 0;
  let chunkIndex = 0;

  while (start < text.length) {
    let end = Math.min(start + chunkSize, text.length);

    // Try to avoid splitting words
    if (end < text.length) {
      const nextSpace = text.indexOf(" ", end);

      if (nextSpace !== -1 && nextSpace - end <= 100) {
        end = nextSpace;
      } else {
        const previousSpace = text.lastIndexOf(" ", end);

        if (previousSpace > start) {
          end = previousSpace;
        }
      }
    }

    const content = text.slice(start, end).trim();

    if (content) {
      chunks.push({
        content,
        chunkIndex,
        startChar: start,
        endChar: end
      });

      chunkIndex++;
    }

    if (end >= text.length) {
      break;
    }

    start = end - overlap;
  }

  return chunks;
};