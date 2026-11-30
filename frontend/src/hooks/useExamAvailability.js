import { useEffect, useState } from 'react';

// UI guard only. The API independently enforces the server's appointment time.
export default function useExamAvailability() {
  const [now, setNow] = useState(() => Date.now());
  useEffect(() => {
    const timer = setInterval(() => setNow(Date.now()), 1000);
    return () => clearInterval(timer);
  }, []);
  return (appointment) => appointment?.status === 'Checked-in'
    && Boolean(appointment.starts_at)
    && now >= Date.parse(appointment.starts_at);
}
