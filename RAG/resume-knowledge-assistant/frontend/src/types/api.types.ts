
export interface HealthResponse {
  success: boolean;
  message: string;
  data: {
    status: string;
    environment: string;
    timestamp: string;
  };
}

export interface ApiErrorResponse {
  error: string
  stack?: string
}
