import { createLazyFileRoute } from '@tanstack/react-router'
import { AIConsole } from '@/pages'

export const Route = createLazyFileRoute('/ai-console')({ component: AIConsole })
