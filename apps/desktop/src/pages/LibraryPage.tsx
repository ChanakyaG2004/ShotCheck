import { IndexProgress } from '../components/IndexProgress';
import { useLibrary } from '../hooks/useLibrary';
import type { Library } from '../types/api';
import { usePhotos } from '../hooks/usePhotos';
import { PhotoGrid } from '../components/PhotoGrid';

export function LibraryPage({ initial, onBack }: { initial: Library; onBack: () => void }) {
  const { library, job, error, starting, start, cancel } = useLibrary(initial);
  const gallery = usePhotos(library.id, `${library.photo_count}:${library.last_indexed_at}`);
  return <>
    <button onClick={onBack}>← My Libraries</button>
    <div className="page-heading"><div><h1>{library.name}</h1><p className="muted">{library.photo_count.toLocaleString()} indexed photos</p><p className="path">{library.folder_path}</p></div>
      <button className="primary" onClick={() => void start()} disabled={starting || !!library.active_job_id}>{starting ? 'Starting…' : 'Reindex'}</button></div>
    {error && <p role="alert" className="error">{error}</p>}
    {job && <IndexProgress job={job} onCancel={() => void cancel()} />}
    {gallery.error && <p className="error" role="alert">{gallery.error} <button onClick={() => void gallery.retry()}>Retry</button></p>}
    <PhotoGrid photos={gallery.photos} />
    {gallery.loading && <p role="status">Loading photos…</p>}
    {gallery.photos.length < gallery.total && <button disabled={gallery.loading} onClick={() => void gallery.loadMore()}>Load more photos</button>}
    {!library.photo_count && !library.active_job_id && <div className="empty"><h2>Ready when you are</h2><p>Click Reindex to discover photos in this folder.</p></div>}
  </>;
}
