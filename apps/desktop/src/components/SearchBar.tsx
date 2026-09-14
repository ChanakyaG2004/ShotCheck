import { useState } from 'react';

export function SearchBar({ onSearch, busy, onClear, hasResults }: { onSearch: (query: string) => void; busy: boolean; onClear: () => void; hasResults: boolean }) {
  const [query, setQuery] = useState('');
  return <form className="search-bar" onSubmit={e => { e.preventDefault(); if (query.trim()) onSearch(query.trim()); }}>
    <label className="sr-only" htmlFor="photo-search">Describe a photo</label>
    <input id="photo-search" value={query} onChange={e => setQuery(e.target.value)} maxLength={500} placeholder="Describe the photo you're looking for…" />
    <button className="primary" disabled={busy || !query.trim()} type="submit">{busy ? 'Searching…' : 'Search'}</button>
    {hasResults && <button type="button" onClick={() => { setQuery(''); onClear(); }}>Clear</button>}
  </form>;
}
