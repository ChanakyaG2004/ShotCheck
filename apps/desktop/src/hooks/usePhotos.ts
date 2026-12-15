import { useCallback, useEffect, useRef, useState } from 'react';
import { request } from '../services/api';
import type { Photo, PhotoPage } from '../types/api';

export function usePhotos(libraryId: string, revision: string) {
  const [photos, setPhotos] = useState<Photo[]>([]);
  const [total, setTotal] = useState(0);
  const [cursor, setCursor] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const latest = useRef<AbortController | null>(null);
  // A null cursor loads the first page; otherwise the page after that keyset cursor.
  const load = useCallback(async (after: string | null) => {
    latest.current?.abort();
    const abort = new AbortController(); latest.current = abort;
    setLoading(true);
    try {
      const query = `limit=100${after ? `&cursor=${encodeURIComponent(after)}` : ''}`;
      const page = await request<PhotoPage>(`/api/libraries/${libraryId}/photos?${query}`, { signal: abort.signal });
      if (abort.signal.aborted) return;
      setPhotos(previous => after ? [...previous, ...page.items.filter(p => !previous.some(old => old.id === p.id))] : page.items);
      setTotal(page.total); setCursor(page.next_cursor ?? null); setError('');
    } catch (e) { if (!abort.signal.aborted) setError(e instanceof Error ? e.message : 'Could not load photos.'); }
    finally { if (!abort.signal.aborted) setLoading(false); }
  }, [libraryId]);
  useEffect(() => {
    void load(null);
    return () => latest.current?.abort();
  }, [load, revision]);
  return {
    photos, total, loading, error, hasMore: cursor !== null,
    loadMore: () => cursor ? load(cursor) : Promise.resolve(), retry: () => load(null),
  };
}
