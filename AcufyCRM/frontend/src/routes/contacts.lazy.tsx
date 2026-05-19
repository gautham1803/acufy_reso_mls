import { createLazyFileRoute } from '@tanstack/react-router'
import { Contacts } from '@/pages'

export const Route = createLazyFileRoute('/contacts')({ component: Contacts })
