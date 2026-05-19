import { createLazyFileRoute, useNavigate } from '@tanstack/react-router'
import React from 'react'
import { Admin } from '@/pages'
import { useUserStore } from '@/stores/userStore'

function AdminGuard() {
  const user = useUserStore((s) => s.user)
  const navigate = useNavigate()

  React.useEffect(() => {
    if (user && user.role !== 'admin') {
      void navigate({ to: '/dashboard' })
    }
  }, [user, navigate])

  if (!user) return null

  if (user.role !== 'admin') {
    return (
      <main className="p-8 bg-bg-primary min-h-screen flex flex-col items-center justify-center">
        <p className="text-4xl mb-4">🔒</p>
        <h1 className="text-2xl font-bold text-text-primary mb-2">Access Denied</h1>
        <p className="text-text-secondary">Admin role required to access this page.</p>
      </main>
    )
  }

  return <Admin />
}

export const Route = createLazyFileRoute('/admin')({ component: AdminGuard })
