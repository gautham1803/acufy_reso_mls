import { createLazyFileRoute } from '@tanstack/react-router'
import { Deals } from '@/pages'

export const Route = createLazyFileRoute('/deals')({ component: Deals })
