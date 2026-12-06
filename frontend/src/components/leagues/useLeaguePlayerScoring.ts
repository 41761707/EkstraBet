"use client";

import { useEffect, useRef, useState } from "react";

import { ApiError, getLeaguePlayerScoring } from "@/lib/apiClient";
import {
  shouldFetchLeaguePlayerScoring,
  type LeaguePlayerScoringLoadStatus,
} from "@/lib/leaguePlayerScoringSort";
import type { LeaguePlayerScoringResponse } from "@/types/api";

const FALLBACK_ERROR = "Nie udało się pobrać klasyfikacji zawodników.";

interface LeaguePlayerScoringState {
  status: LeaguePlayerScoringLoadStatus;
  data: LeaguePlayerScoringResponse | null;
  error: string | null;
}

/** Load scoring once when the expander opens. A new season or phase resets it. */
export function useLeaguePlayerScoring(
  leagueId: number,
  seasonId: number,
  phase: number | undefined,
  isOpen: boolean,
): LeaguePlayerScoringState {
  const [status, setStatus] = useState<LeaguePlayerScoringLoadStatus>("idle");
  const [data, setData] = useState<LeaguePlayerScoringResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const statusRef = useRef<LeaguePlayerScoringLoadStatus>("idle");

  useEffect(() => {
    statusRef.current = "idle";
    setStatus("idle");
    setData(null);
    setError(null);
  }, [leagueId, seasonId, phase]);

  useEffect(() => {
    if (!shouldFetchLeaguePlayerScoring(isOpen, statusRef.current)) {
      return;
    }
    statusRef.current = "loading";
    setStatus("loading");
    let cancelled = false;
    void getLeaguePlayerScoring(leagueId, seasonId, phase)
      .then((response) => {
        if (cancelled) {
          return;
        }
        statusRef.current = "success";
        setData(response);
        setStatus("success");
      })
      .catch((loadError: unknown) => {
        if (cancelled) {
          return;
        }
        statusRef.current = "error";
        setData(null);
        setError(messageFromUnknown(loadError));
        setStatus("error");
      });
    return () => {
      cancelled = true;
      // Zamknięcie w trakcie ładowania ma pozwolić na ponowną próbę.
      if (statusRef.current === "loading") {
        statusRef.current = "idle";
        setStatus("idle");
      }
    };
  }, [isOpen, leagueId, seasonId, phase]);

  return { status, data, error };
}

function messageFromUnknown(loadError: unknown): string {
  if (loadError instanceof ApiError) {
    return loadError.message;
  }
  return FALLBACK_ERROR;
}
