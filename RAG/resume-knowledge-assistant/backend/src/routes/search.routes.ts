import { Router } from "express";
import { createQueryEmbedding } from "../controllers/search.controller.js";

const router = Router();

router.post("/embedding", createQueryEmbedding);

export default router;