import crypto from "crypto";
import fs from "fs";
import path from "path";
import multer from "multer";
import type { NextFunction, Request, Response } from "express";
import { HttpError } from "./error.middleware";

export const UPLOAD_DIR = path.resolve(__dirname, "../../uploads");
export const MAX_FILE_SIZE = 10 * 1024 * 1024; // 10 MB
const uploadDirectory = path.join(process.cwd(), "uploads");

if (!fs.existsSync(uploadDirectory)) {
  fs.mkdirSync(uploadDirectory, { recursive: true });
}

const storage = multer.diskStorage({
  destination: (_req, _file, callback) => {
    callback(null, uploadDirectory);
  },

  filename: (_req, file, callback) => {
    const uniqueName = `${Date.now()}-${crypto.randomUUID()}.pdf`;
    callback(null, uniqueName);
  }
});

const fileFilter: multer.Options["fileFilter"] = (
  _req,
  file,
  callback
) => {
  const extension = path.extname(file.originalname).toLowerCase();

  if (extension !== ".pdf" || file.mimetype !== "application/pdf") {
    callback(new Error("Only PDF files are allowed"));
    return;
  }

  callback(null, true);
};

export const upload = multer({
  storage,
  fileFilter,
  limits: {
    fileSize: MAX_FILE_SIZE,
    files: 1
  }
});

/** Accepts a single PDF in the "file" form field and maps Multer errors to HttpErrors. */
export const uploadPdf = (req: Request, res: Response, next: NextFunction): void => {
  upload.single("file")(req, res, (err: unknown) => {
    if (!err) return next();

    if (err instanceof multer.MulterError) {
      if (err.code === "LIMIT_FILE_SIZE") {
        return next(new HttpError(413, "File too large. Maximum size is 10 MB"));
      }
      if (err.code === "LIMIT_UNEXPECTED_FILE") {
        return next(new HttpError(400, 'Unexpected field. Use the "file" field'));
      }
      return next(new HttpError(400, err.message));
    }
    next(err);
  });
};
