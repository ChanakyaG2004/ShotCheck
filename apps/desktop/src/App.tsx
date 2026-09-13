import { useHealth } from './hooks/useHealth';

export default function App() {
  const health = useHealth();
  return <main className="shell">
    <header><strong>ShotCheck</strong><span data-testid="health">Backend {health}</span></header>
    <p className="eyebrow">YOUR PHOTOS. ON YOUR MAC.</p>
    <h1>My Libraries</h1>
    <p>Your local photo workspace is ready.</p>
    {health === 'offline' && <p role="alert">Backend unavailable. Start it with npm run backend.</p>}
  </main>;
}
