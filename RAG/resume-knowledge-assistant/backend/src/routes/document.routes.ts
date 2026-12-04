import { Router } from "express";
import {
  getDocumentById,
  uploadDocument,
} from "../controllers/document.controller";
import { upload } from "../middleware/upload.middleware.js";
import { validatePdfSignature } from "../middleware/pdf-validation.middleware.js";

const router = Router();

router.post(
  "/upload",
  upload.single("file"),
  validatePdfSignature,
  uploadDocument,
);

router.get("/:id", getDocumentById);

export default router;
