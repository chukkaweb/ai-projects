import { Router } from "express";

import {
  createDocumentChunks,
  generateDocumentEmbeddings,
  getDocumentChunks,
} from "../controllers/chunk.controller.js";

const router = Router();

router.post("/:id", createDocumentChunks);

router.get("/:id", getDocumentChunks);

router.post("/:id/embeddings", generateDocumentEmbeddings);

export default router;