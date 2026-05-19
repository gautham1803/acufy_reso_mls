import React, { useMemo } from 'react'
import type { Contact, Account, Product } from '@/types'

type DataTableEntity = (Contact | Account | Product | any) & { id: string | number }

interface Column<T> {
  key: keyof T
  label: string
  width?: string
  render?: (value: any, row: T) => React.ReactNode
  sortable?: boolean
}

interface DataTableProps<T extends DataTableEntity> {
  data: T[] | { items: T[] }
  columns: Column<T>[]
  onRowClick?: (row: T) => void
  selectable?: boolean
  onSelectionChange?: (selectedIds: (string | number)[]) => void
  isLoading?: boolean
  emptyMessage?: string
  paginated?: boolean
  pageSize?: number
}

export function DataTable<T extends DataTableEntity>({
  data,
  columns,
  onRowClick,
  selectable,
  onSelectionChange,
  isLoading,
  emptyMessage = 'No data',
  paginated = true,
  pageSize = 10,
}: DataTableProps<T>) {
  const [sortKey, setSortKey] = React.useState<keyof T | null>(null)
  const [sortDir, setSortDir] = React.useState<'asc' | 'desc'>('asc')
  const [selectedIds, setSelectedIds] = React.useState<Set<string | number>>(new Set())
  const [currentPage, setCurrentPage] = React.useState(0)

  const rows: T[] = Array.isArray(data) ? data : (data && (data as any).items) ? (data as any).items : []

  const sortedData = useMemo(() => {
    if (!sortKey) return rows
    return [...rows].sort((a, b) => {
      const aVal = a[sortKey]
      const bVal = b[sortKey]
      if (aVal < bVal) return sortDir === 'asc' ? -1 : 1
      if (aVal > bVal) return sortDir === 'asc' ? 1 : -1
      return 0
    })
  }, [rows, sortKey, sortDir])

  const paginatedData = useMemo(() => {
    if (!paginated) return sortedData
    const start = currentPage * pageSize
    return sortedData.slice(start, start + pageSize)
  }, [sortedData, currentPage, pageSize, paginated])

  const totalPages = paginated ? Math.ceil(sortedData.length / pageSize) : 1

  const handleSort = (key: keyof T) => {
    if (sortKey === key) {
      setSortDir(sortDir === 'asc' ? 'desc' : 'asc')
    } else {
      setSortKey(key)
      setSortDir('asc')
    }
  }

  const handleSelectAll = (checked: boolean) => {
    if (checked) {
      const ids = new Set(paginatedData.map((row: any) => row.id as string | number))
      setSelectedIds(ids)
      onSelectionChange?.(Array.from(ids))
    } else {
      setSelectedIds(new Set())
      onSelectionChange?.([])
    }
  }

  const handleSelectRow = (id: string | number, checked: boolean) => {
    const newIds = new Set(selectedIds)
    if (checked) {
      newIds.add(id)
    } else {
      newIds.delete(id)
    }
    setSelectedIds(newIds)
    onSelectionChange?.(Array.from(newIds))
  }

  if (isLoading) {
    return (
      <div className="card p-8 text-center">
        <div className="inline-block w-6 h-6 border-2 border-accent-primary border-t-transparent rounded-full animate-spin mb-3" />
        <p className="text-sm text-text-secondary">Loading…</p>
      </div>
    )
  }

  if (rows.length === 0) {
    return (
      <div className="card p-8 text-center">
        <p className="text-sm text-text-secondary">{emptyMessage}</p>
      </div>
    )
  }

  return (
    <div className="overflow-x-auto">
      <table className="w-full border-collapse">
        <thead className="bg-bg-tertiary">
          <tr>
            {selectable && (
              <th className="px-4 py-3 text-left">
                <input
                  type="checkbox"
                  checked={selectedIds.size === paginatedData.length && paginatedData.length > 0}
                  onChange={(e) => handleSelectAll(e.target.checked)}
                  className="w-4 h-4 cursor-pointer"
                />
              </th>
            )}
            {columns.map((column) => (
              <th
                key={String(column.key)}
                style={{ width: column.width }}
                className="px-4 py-3 text-left text-xs font-semibold text-text-muted uppercase tracking-wider cursor-pointer hover:text-text-primary transition-colors"
                onClick={() => column.sortable && handleSort(column.key)}
              >
                <div className="flex items-center gap-2">
                  {column.label}
                  {column.sortable && sortKey === column.key && (
                    <span>{sortDir === 'asc' ? '↑' : '↓'}</span>
                  )}
                </div>
              </th>
            ))}
          </tr>
        </thead>
        <tbody className="divide-y divide-bg-tertiary">
          {paginatedData.map((row: any) => (
            <tr
              key={row.id}
              onClick={() => onRowClick?.(row)}
              className="hover:bg-bg-tertiary transition-colors cursor-pointer"
            >
              {selectable && (
                <td className="px-4 py-3">
                  <input
                    type="checkbox"
                    checked={selectedIds.has(row.id as string | number)}
                    onChange={(e) => handleSelectRow(row.id as string | number, e.target.checked)}
                    onClick={(e) => e.stopPropagation()}
                    className="w-4 h-4 cursor-pointer"
                  />
                </td>
              )}
              {columns.map((column) => (
                <td key={String(column.key)} className="px-4 py-3 text-sm text-text-primary">
                  {column.render ? column.render(row[column.key], row) : row[column.key]}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
      {paginated && totalPages > 1 && (
        <div className="flex items-center justify-between mt-4 text-sm text-text-secondary">
          <span>Page {currentPage + 1} of {totalPages}</span>
          <div className="flex gap-2">
            <button onClick={() => setCurrentPage((p) => Math.max(0, p - 1))} disabled={currentPage === 0} className="px-3 py-1 rounded disabled:opacity-50 hover:bg-bg-tertiary transition-colors">← Prev</button>
            <button onClick={() => setCurrentPage((p) => Math.min(totalPages - 1, p + 1))} disabled={currentPage === totalPages - 1} className="px-3 py-1 rounded disabled:opacity-50 hover:bg-bg-tertiary transition-colors">Next →</button>
          </div>
        </div>
      )}
    </div>
  )
}
