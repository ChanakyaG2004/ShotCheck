import type { IndexJob } from '../types/api';

export function IndexProgress({ job, onCancel }: { job: IndexJob; onCancel: () => void }) {
  const active = ['queued', 'scanning', 'indexing'].includes(job.status);
  const percent = job.total_files ? Math.round(job.processed_files / job.total_files * 100) : 0;
  return <section className="progress-panel" aria-label="Indexing progress" aria-live="polite">
    <div className="row"><strong>{job.status === 'scanning' ? 'Discovering photos…' : job.status === 'queued' ? 'Waiting to index…' : `Indexing ${job.status}`}</strong>
      {active && <button onClick={onCancel}>Cancel</button>}</div>
    <progress max={100} value={percent} aria-label="Photos processed" />
    <div className="row"><span>{job.processed_files.toLocaleString()} / {job.total_files.toLocaleString()} · {percent}%</span>
      <span>Indexed: {job.indexed_files} · Skipped: {job.skipped_files} · Failed: {job.failed_files}</span></div>
    {job.error_message && <p role="alert" className="error">{job.error_message}</p>}
    {job.failed_files > 0 && <p className="muted">Some images could not be read. Check the backend log for filenames.</p>}
  </section>;
}
