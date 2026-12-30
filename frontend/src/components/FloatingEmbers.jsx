import { useMemo } from 'react';

export default function FloatingEmbers({ count = 18, color = 'var(--gold-soft)' }) {
  const embers = useMemo(() => {
    return Array.from({ length: count }, (_, idx) => {
      const size = 3 + ((idx * 7) % 5);
      const left = ((idx * 19 + 7) % 96) + 2;
      const duration = 9 + ((idx * 5) % 9);
      const delay = -((idx * 2.3) % 10);
      return { id: idx, size, left, duration, delay };
    });
  }, [count]);

  return (
    <div className="floating-embers" aria-hidden="true">
      {embers.map((ember) => (
        <span
          key={ember.id}
          className="ember"
          style={{
            width: `${ember.size}px`,
            height: `${ember.size}px`,
            left: `${ember.left}%`,
            backgroundColor: color,
            animationDuration: `${ember.duration}s`,
            animationDelay: `${ember.delay}s`,
          }}
        />
      ))}
    </div>
  );
}
