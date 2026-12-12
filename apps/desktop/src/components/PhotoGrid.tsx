import type { Photo } from '../types/api';
import { LocalImage } from './LocalImage';
import { MatchLabel } from './MatchLabel';

export function PhotoGrid({ photos, onSelect }: { photos: Photo[]; onSelect?: (photo: Photo) => void }) {
  return <div className="photo-grid">{photos.map(photo => <button key={photo.id} className="photo-card" onClick={() => onSelect?.(photo)} aria-label={`Preview ${photo.filename}`}>
    <LocalImage path={photo.thumbnail_url} alt={photo.filename} />
    <div className="photo-caption"><span title={photo.filename}>{photo.filename}</span><MatchLabel match={photo.match} score={photo.score} /></div>
  </button>)}</div>;
}
