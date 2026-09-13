import { useEffect, useState } from 'react';
import { request } from '../services/api';

export function useHealth(): 'connecting' | 'online' | 'offline' {
  const [status, setStatus] = useState<'connecting' | 'online' | 'offline'>('connecting');
  useEffect(() => {
    let active = true;
    const check = () => request<{ status: string }>('/api/health')
      .then(() => { if (active) setStatus('online'); })
      .catch(() => { if (active) setStatus('offline'); });
    void check();
    const timer = setInterval(() => void check(), 5000);
    return () => { active = false; clearInterval(timer); };
  }, []);
  return status;
}
