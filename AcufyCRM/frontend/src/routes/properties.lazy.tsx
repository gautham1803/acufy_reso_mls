import { createLazyFileRoute } from '@tanstack/react-router'
import { Properties } from '@/pages'

export const Route = createLazyFileRoute('/properties')({ component: Properties })
