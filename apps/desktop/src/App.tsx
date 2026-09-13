import { useHealth } from './hooks/useHealth';
import { LibrariesPage } from './pages/LibrariesPage';
import { useState } from 'react';
import type { Library } from './types/api';

export default function App() {
  const health = useHealth();
  const [library, setLibrary] = useState<Library | null>(null);
  return <main className="shell">
    <header><strong>ShotCheck</strong><span data-testid="health">Backend {health}</span></header>
    {health === 'offline' && <p role="alert">Backend unavailable. Start it with npm run backend.</p>}
    {library ? <><button onClick={() => setLibrary(null)}>← My Libraries</button><h1>{library.name}</h1><p>{library.folder_path}</p><p>Indexing is coming next.</p></> : <LibrariesPage onOpen={setLibrary} />}
  </main>;
}
