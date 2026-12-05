export function RepoForgeMark({ size = 28 }: { size?: number }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 32 32"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      aria-hidden="true"
    >
      <path
        d="M16 2.5L28 9.25V22.75L16 29.5L4 22.75V9.25L16 2.5Z"
        stroke="currentColor"
        strokeWidth="2.2"
        strokeLinejoin="round"
      />
      <path
        d="M9.5 13H22.5L20.5 17H13.5V21H10.5V17L9.5 13Z"
        fill="currentColor"
      />
      <circle cx="21.5" cy="20.5" r="2.2" fill="#E5481B" />
    </svg>
  );
}
