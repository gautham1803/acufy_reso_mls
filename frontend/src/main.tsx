import React from 'react'
import ReactDOM from 'react-dom/client'
import { Auth0Provider } from '@auth0/auth0-react'
import { GoogleOAuthProvider } from '@react-oauth/google'
import App from './App'
import './index.css'

const GOOGLE_CLIENT_ID = import.meta.env.VITE_GOOGLE_CLIENT_ID as string

// Auth0 — optional. When not configured the Provider still mounts but login
// buttons fall back to demo mode (checked via VITE_AUTH0_DOMAIN at runtime).
const AUTH0_DOMAIN    = (import.meta.env.VITE_AUTH0_DOMAIN    as string) || 'placeholder.auth0.com'
const AUTH0_CLIENT_ID = (import.meta.env.VITE_AUTH0_CLIENT_ID as string) || 'placeholder'
const AUTH0_AUDIENCE  = import.meta.env.VITE_AUTH0_AUDIENCE   as string | undefined

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <Auth0Provider
      domain={AUTH0_DOMAIN}
      clientId={AUTH0_CLIENT_ID}
      authorizationParams={{
        redirect_uri: window.location.origin,
        ...(AUTH0_AUDIENCE ? { audience: AUTH0_AUDIENCE } : {}),
      }}
      cacheLocation="localstorage"
    >
      <GoogleOAuthProvider clientId={GOOGLE_CLIENT_ID || ''}>
        <App />
      </GoogleOAuthProvider>
    </Auth0Provider>
  </React.StrictMode>,
)
