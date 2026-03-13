/**
 * Theme Store (Zustand)
 *
 * DECISION: We persist the theme to localStorage so it survives page
 * refreshes. On store creation, we read the saved preference (or default
 * to 'light').
 *
 * DECISION: We apply the 'dark' class to document.documentElement (<html>)
 * because Tailwind's dark: variant uses the .dark class strategy.
 * This is done imperatively (side effect in the action) rather than via
 * useEffect, because the store is a singleton and the theme should apply
 * immediately — even before React renders.
 */
import { create } from 'zustand'

/**
 * Read initial theme from localStorage, falling back to 'light'.
 * Apply the class immediately to prevent a flash of wrong theme.
 */
function getInitialTheme() {
  const saved = localStorage.getItem('clauderocks-theme')
  const theme = saved === 'dark' ? 'dark' : 'light'
  // Apply immediately so Tailwind dark: classes work on first render
  if (theme === 'dark') {
    document.documentElement.classList.add('dark')
  } else {
    document.documentElement.classList.remove('dark')
  }
  return theme
}

const useThemeStore = create((set) => ({
  theme: getInitialTheme(),

  /** Toggle between light and dark themes. */
  toggleTheme: () => {
    set((state) => {
      const newTheme = state.theme === 'light' ? 'dark' : 'light'

      // Persist to localStorage
      localStorage.setItem('clauderocks-theme', newTheme)

      // Apply the CSS class to <html> for Tailwind dark: variant
      if (newTheme === 'dark') {
        document.documentElement.classList.add('dark')
      } else {
        document.documentElement.classList.remove('dark')
      }

      return { theme: newTheme }
    })
  },
}))

export default useThemeStore
