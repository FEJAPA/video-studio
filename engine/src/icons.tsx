// Original stroke icons (24x24 grid, 2px stroke, round caps). No third-party icon sets.
import React from 'react';

const P: Record<string, React.ReactNode> = {
  'arrow-right': <path d="M4 12h15M13 6l6 6-6 6" />,
  'arrow-down': <path d="M12 4v15M6 13l6 6 6-6" />,
  'arrow-up': <path d="M12 20V5M6 11l6-6 6 6" />,
  check: <path d="M4 12.5l5 5L20 6.5" />,
  x: <path d="M6 6l12 12M18 6L6 18" />,
  star: <path d="M12 3l2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1L3.2 9.5l6.1-.9z" />,
  fire: <path d="M12 21c-4 0-7-2.8-7-6.6 0-3.1 2.1-5 3.4-7.4.5 1.7 1.3 2.8 2.4 3.4C11 6.8 12.4 4.4 15 3c-.4 2.6.6 4.6 2.2 6.4 1.2 1.4 1.8 3 1.8 5C19 18.2 16 21 12 21z" />,
  bolt: <path d="M13 2L4 14h7l-1 8 9-12h-7z" />,
  brain: <path d="M9 4a3 3 0 00-3 3 3 3 0 00-2 5 3 3 0 002 5 3 3 0 003 3V4zM15 4a3 3 0 013 3 3 3 0 012 5 3 3 0 01-2 5 3 3 0 01-3 3V4zM9 9H7M15 9h2M9 14H7.5M15 14h1.5" />,
  robot: <path d="M12 3v3M6 8h12a2 2 0 012 2v7a2 2 0 01-2 2H6a2 2 0 01-2-2v-7a2 2 0 012-2zM9 13h.01M15 13h.01M9.5 16.5h5M2 12v3M22 12v3" />,
  chat: <path d="M4 5h16v11H9l-5 4z" />,
  play: <path d="M7 4l13 8-13 8z" />,
  heart: <path d="M12 20s-7-4.4-7-10a4 4 0 017-2.6A4 4 0 0119 10c0 5.6-7 10-7 10z" />,
  eye: <path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12zM12 15a3 3 0 100-6 3 3 0 000 6z" />,
  clock: <path d="M12 21a9 9 0 100-18 9 9 0 000 18zM12 7v5l3 2" />,
  money: <path d="M3 7h18v10H3zM12 15a3 3 0 100-6 3 3 0 000 6zM6 10v.01M18 14v.01" />,
  warning: <path d="M12 3l10 18H2zM12 10v5M12 18v.01" />,
  sparkle: <path d="M12 3c.6 4.2 2.8 6.4 7 7-4.2.6-6.4 2.8-7 7-.6-4.2-2.8-6.4-7-7 4.2-.6 6.4-2.8 7-7zM19 3v4M17 5h4" />,
  'chart-up': <path d="M3 20h18M5 16l5-5 4 3 6-7M15 7h5v5" />,
  lock: <path d="M6 11h12v10H6zM8.5 11V8a3.5 3.5 0 017 0v3" />,
  globe: <path d="M12 21a9 9 0 100-18 9 9 0 000 18zM3 12h18M12 3c2.5 2.6 3.5 5.6 3.5 9s-1 6.4-3.5 9c-2.5-2.6-3.5-5.6-3.5-9s1-6.4 3.5-9z" />,
  code: <path d="M8 7l-5 5 5 5M16 7l5 5-5 5M14 4l-4 16" />,
  search: <path d="M10.5 17a6.5 6.5 0 100-13 6.5 6.5 0 000 13zM15.5 15.5L21 21" />,
  bell: <path d="M6 16V11a6 6 0 0112 0v5l2 2H4zM10 21h4" />,
  user: <path d="M12 12a4 4 0 100-8 4 4 0 000 8zM4 21c1-4 4-6 8-6s7 2 8 6" />,
  phone: <path d="M7 2h10v20H7zM11 18h2" />,
  rocket: <path d="M12 3c3 2 5 5 5 9l-2 4H9l-2-4c0-4 2-7 5-9zM12 10v.01M9 16l-3 3M15 16l3 3M10 20h4" />,
  target: <path d="M12 21a9 9 0 100-18 9 9 0 000 18zM12 16a4 4 0 100-8 4 4 0 000 8zM12 12v.01" />,
  question: <path d="M12 21a9 9 0 100-18 9 9 0 000 18zM9.5 9a2.5 2.5 0 115 .5c0 1.5-2.5 2-2.5 4M12 17v.01" />,
  infinity: <path d="M6.5 15.5a3.5 3.5 0 110-7c3.5 0 7.5 7 11 7a3.5 3.5 0 000-7c-3.5 0-7.5 7-11 7z" />,
};

export const ICON_NAMES = Object.keys(P);

export const Icon: React.FC<{name: string; size?: number; color?: string; stroke?: number; dash?: number}> = ({name, size = 120, color = '#fff', stroke = 2, dash}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke={color} strokeWidth={stroke} strokeLinecap="round" strokeLinejoin="round"
    style={dash !== undefined ? {strokeDasharray: 80, strokeDashoffset: dash} : undefined}>
    {P[name] ?? P.sparkle}
  </svg>
);
