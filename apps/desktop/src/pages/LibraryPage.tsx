import { IndexProgress } from '../components/IndexProgress';
import { useLibrary } from '../hooks/useLibrary';
import type { Library } from '../types/api';

export function LibraryPage({ initial, onBack }: { initial: Library; onBack: () => void }) {
  const { library, job, error, starting, start, cancel } = useLibrary(initial);
  return <>
    <button onClick={onBack}>← My Libraries</button>
    <div className="page-heading"><div><h1>{library.name}</h1><p className="muted">{library.photo_count.toLocaleString()} indexed photos</p><p className="path">{library.folder_path}</p></div>
      <button className="primary" onClick={() => void start()} disabled={starting || !!library.active_job_id}>{starting ? 'Starting…' : 'Reindex'}</button></div>
    {error && <p role="alert" className="error">{error}</p>}
    {job && <IndexProgress job={job} onCancel={() => void cancel()} />}
    {!library.photo_count && !library.active_job_id && <div className="empty"><h2>Ready when you are</h2><p>Click Reindex to discover photos in this folder.</p></div>}
  </>;
}
