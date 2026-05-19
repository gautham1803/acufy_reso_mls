import { createLazyFileRoute } from '@tanstack/react-router'
import { Notifications } from '@/pages/Notifications'

export const Route = createLazyFileRoute('/notifications')({ component: Notifications })
