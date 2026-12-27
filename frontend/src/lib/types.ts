// Shapes returned by the Django API. Full reference: http://localhost:8000/api/docs/

export type Page<T> = { count: number; results: T[] };

export type StockLevel = {
  id: number;
  warehouse_name: string;
  product_name: string;
  product_sku: string;
  quantity: number;
  expected_quantity: number | null;
  discrepancy: number | null;
};

export type DetectionEvent = {
  id: number;
  camera_name: string;
  warehouse_name: string;
  event_type: "INBOUND" | "OUTBOUND";
  quantity: number;
  confidence: number;
  occurred_at: string;
  status: "PENDING" | "APPLIED" | "REJECTED";
  product_name: string | null;
};

export type Product = { id: number; sku: string; name: string };
