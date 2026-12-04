import cors from "cors";
import express from "express";
import helmet from "helmet";
import { config } from "./config";
import { errorHandler, notFound } from "./middleware/error.middleware";
import healthRoutes from "./routes/health.routes";
import aiRoutes from "./routes/ai.routes.js";
import documentRoutes from "./routes/document.routes";
import chunkRoutes from "./routes/chunk.routes.js";
import searchRoutes from "./routes/search.routes.js";

const app = express();

app.use(helmet());
app.use(cors({ origin: config.clientUrl }));
app.use(express.json({ limit: "1mb" }));

app.use("/api/health", healthRoutes);
app.use("/api/ai", aiRoutes);
app.use("/api/documents", documentRoutes);
app.use("/api/chunks", chunkRoutes);
app.use("/api/search", searchRoutes);

app.use(notFound);
app.use(errorHandler);

export default app;
