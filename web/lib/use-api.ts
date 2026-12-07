"use client";

import { useCallback, useEffect, useState } from "react";

import { api } from "./api";

export function useApi<T>(path: string | null) {
  const [data, setData] = useState<T | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(Boolean(path));
  const [version, setVersion] = useState(0);

  const reload = useCallback(() => setVersion((value) => value + 1), []);

  useEffect(() => {
    if (!path) {
      setLoading(false);
      return;
    }
    let active = true;
    setLoading(true);
    setError(null);
    api.get<T>(path).then(
      (payload) => {
        if (active) setData(payload);
      },
      (failure: Error) => {
        if (active) setError(failure.message);
      }
    ).finally(() => {
      if (active) setLoading(false);
    });
    return () => {
      active = false;
    };
  }, [path, version]);

  return { data, error, loading, reload, setData };
}
