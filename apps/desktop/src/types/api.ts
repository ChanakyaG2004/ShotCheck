export interface Library {
  id: string; name: string; folder_path: string;
  created_at: string; updated_at: string; last_indexed_at: string | null;
  photo_count: number; index_status: string | null; active_job_id: string | null;
}
