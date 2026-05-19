import { createLazyFileRoute } from '@tanstack/react-router'
import { Approvals } from '@/pages'

export const Route = createLazyFileRoute('/approvals')({ component: Approvals })
