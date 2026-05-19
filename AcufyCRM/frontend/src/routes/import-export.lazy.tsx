import { createLazyFileRoute } from '@tanstack/react-router'
import { ImportExport } from '@/pages'

export const Route = createLazyFileRoute('/import-export')({ component: ImportExport })
