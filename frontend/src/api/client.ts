import axios, { AxiosError } from "axios";

export const http = axios.create({
  baseURL: `${import.meta.env.VITE_API_URL}`,
  headers: {
    Accept: "application/json",
    "Content-Type": "application/json",
  },
});

export function getErrorMessage(error: unknown): string {
  if (axios.isAxiosError(error)) {
    const detail = (error as AxiosError<{ detail?: unknown }>).response?.data?.detail;
    if (typeof detail === "string") return detail;
    if (Array.isArray(detail)) return "Données invalides";   // erreur 422 de validation
    return error.message;
  }
  
  return "Erreur inconnue";
}