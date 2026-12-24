import { useQuery } from "@tanstack/react-query";
import { api } from "../services/api";

export const useApi = <T,>(path: string, enabled = true) =>
  useQuery({ queryKey: [path], queryFn: () => api<T>(path), enabled });
