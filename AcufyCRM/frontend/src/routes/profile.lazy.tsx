import { createLazyFileRoute } from '@tanstack/react-router'
import { Profile } from '@/pages'

export const Route = createLazyFileRoute('/profile')({ component: Profile })
