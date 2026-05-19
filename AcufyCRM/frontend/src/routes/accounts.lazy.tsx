import { createLazyFileRoute } from '@tanstack/react-router'
import { Accounts } from '@/pages'

export const Route = createLazyFileRoute('/accounts')({ component: Accounts })
