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
    if (!path) return;
    let active = true;
    // Resetting request state before firing the fetch is intentional; the
    // setState calls below happen in the promise callbacks, not synchronously.
    // eslint-disable-next-line react-hooks/set-state-in-effect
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

  return { data, error, loading: path ? loading : false, reload, setData };
}
