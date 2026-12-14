const PATHS = {
  ticket: (
    <path d="M3 6.5A1.5 1.5 0 0 1 4.5 5h15A1.5 1.5 0 0 1 21 6.5V9a3 3 0 0 0 0 6v2.5a1.5 1.5 0 0 1-1.5 1.5h-15A1.5 1.5 0 0 1 3 17.5V15a3 3 0 0 0 0-6zM12 9h5M14 12h3M12 15h5" />
  ),

  check: (
    <>
      <circle cx="12" cy="12" r="9.5" />
      <path d="m8 12.3 2.8 2.8 5.5-5.6" />
    </>
  ),

  people: (
    <>
      <circle cx="12" cy="8.5" r="3" />
      <path d="M6.5 19v-1a5.5 5.5 0 0 1 11 0v1M6.8 11.5a2.5 2.5 0 1 1 .7-4.8M17.2 11.5a2.5 2.5 0 1 0-.7-4.8M2 17.5a4 4 0 0 1 3.2-3.9M22 17.5a4 4 0 0 0-3.2-3.9" />
    </>
  ),

  bell: (
    <path d="M6 10a6 6 0 0 1 12 0c0 5 2 6.5 2 7.5H4C4 16.5 6 15 6 10zM10 20.5a2.2 2.2 0 0 0 4 0" />
  ),

  clock: (
    <>
      <circle cx="12" cy="12" r="9.5" />
      <path d="M12 6.5V12l3.5 2" />
    </>
  ),

  chevron: <path d="m6 9 6 6 6-6" />,

  left: <path d="m15 6-6 6 6 6" />,

  right: <path d="m9 6 6 6-6 6" />,

  close: <path d="M6 6l12 12M18 6 6 18" />,

  search: (
    <>
      <circle cx="11" cy="11" r="6.5" />
      <path d="m16 16 4.5 4.5" />
    </>
  ),

  // Dark mode icons
  moon: <path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79Z" />,
  sun: (
    <>
      <circle cx="12" cy="12" r="4" />
      <path d="M12 2v2M12 20v2M4.93 4.93l1.42 1.42m11.3 11.3 1.42 1.42M2 12h2m16 0h2M4.93 19.07l1.42-1.42m11.3-11.3 1.42-1.42" />
    </>
  ),
};

export default function Icon({ name, size = 20, strokeWidth = 1.8 }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth={strokeWidth}
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      {PATHS[name]}
    </svg>
  );
}
