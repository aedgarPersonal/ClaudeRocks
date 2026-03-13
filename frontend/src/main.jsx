/**
 * Application Entry Point
 *
 * DECISION: StrictMode wraps the entire app to catch common React mistakes
 * during development (double-invokes effects, warns about deprecated APIs).
 *
 * DECISION: BrowserRouter is placed here (not in App) so that App.jsx
 * can focus purely on route definitions without boilerplate.
 *
 * DECISION: Toaster (react-hot-toast) is placed at the root level so that
 * any component anywhere in the tree can fire toast() notifications.
 */
import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter } from 'react-router-dom'
import { Toaster } from 'react-hot-toast'
import App from './App'
import './index.css'

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <BrowserRouter>
      <App />
      <Toaster position="top-right" toastOptions={{ duration: 3000 }} />
    </BrowserRouter>
  </StrictMode>,
)
