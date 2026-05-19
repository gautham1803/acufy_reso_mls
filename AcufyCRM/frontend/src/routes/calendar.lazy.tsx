import { createLazyFileRoute } from '@tanstack/react-router'
import { Calendar } from '@/pages'

export const Route = createLazyFileRoute('/calendar')({ component: Calendar })
