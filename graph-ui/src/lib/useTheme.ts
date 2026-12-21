// The ported hyvmind components read the theme through next-themes' useTheme().
// The local build is fixed to hyvmind's default minimalist-dark theme.
export function useTheme(): { resolvedTheme: string } {
  return { resolvedTheme: "minimalist-dark" };
}
