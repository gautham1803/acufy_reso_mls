import { useQuery, useQueryClient } from '@tanstack/react-query'
import React from 'react'
import { api } from '@/lib/api'
import type { Account } from '@/types'
import { DataTable } from '@/components/specialized'
import { Button, Modal } from '@/components/shared'

export function Accounts() {
  const [selectedAccount, setSelectedAccount] = React.useState<Account | null>(null)
  const [isDetailOpen, setIsDetailOpen] = React.useState(false)
  const [isCreateOpen, setIsCreateOpen] = React.useState(false)
  const [creating, setCreating] = React.useState(false)
  const [deleteTarget, setDeleteTarget] = React.useState<Account | null>(null)
  const [deleting, setDeleting] = React.useState(false)
  const [form, setForm] = React.useState({ name: '', industry: '', website: '', employee_count: '' })
  const queryClient = useQueryClient()

  const { data: accountsPage, isLoading } = useQuery<any>({
    queryKey: ['accounts'],
    queryFn: async () => {
      try {
        return await api.get('/api/v1/accounts')
      } catch {
        const demo = await import('@/data/demoAccounts.json')
        return { items: demo.default }
      }
    },
  })
  const accounts: Account[] = accountsPage?.items ?? []

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault()
    setCreating(true)
    try {
      await api.post('/api/v1/accounts', { ...form, employee_count: form.employee_count ? Number(form.employee_count) : undefined })
      await queryClient.invalidateQueries({ queryKey: ['accounts'] })
      setIsCreateOpen(false)
      setForm({ name: '', industry: '', website: '', employee_count: '' })
    } catch (err) { console.error('Create account error', err) }
    finally { setCreating(false) }
  }

  const handleDelete = async () => {
    if (!deleteTarget) return
    setDeleting(true)
    try {
      await api.delete(`/api/v1/accounts/${deleteTarget.id}`)
      await queryClient.invalidateQueries({ queryKey: ['accounts'] })
      setDeleteTarget(null)
      if (selectedAccount?.id === deleteTarget.id) {
        setIsDetailOpen(false)
        setSelectedAccount(null)
      }
    } catch (err) { console.error('Delete account error', err) }
    finally { setDeleting(false) }
  }

  return (
    <main className="p-8 bg-bg-primary min-h-screen">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-3xl font-bold text-text-primary mb-1">Brokerages</h1>
          <p className="text-text-secondary">{accounts.length} total brokerages</p>
        </div>
        <Button variant="primary" onClick={() => setIsCreateOpen(true)}>+ New Brokerage</Button>
      </div>

      <DataTable
        data={accounts}
        columns={[
          { key: 'name', label: 'Name', sortable: true },
          { key: 'industry', label: 'Industry', render: (v: string) => v || '—' },
          { key: 'website', label: 'Website', render: (v: string) => v ? <a href={`https://${v}`} target="_blank" rel="noreferrer" className="text-accent-primary hover:underline">{v}</a> : '—' },
          { key: 'employee_count', label: 'Employees', render: (v: number) => v?.toLocaleString() ?? '—' },
          {
            key: 'id',
            label: '',
            width: '80px',
            render: (_: string, row: Account) => (
              <button
                className="text-xs text-accent-danger hover:text-accent-danger/80 font-medium"
                onClick={(e) => { e.stopPropagation(); setDeleteTarget(row) }}
              >
                Delete
              </button>
            ),
          },
        ]}
        isLoading={isLoading}
        onRowClick={(a) => { setSelectedAccount(a); setIsDetailOpen(true) }}
        emptyMessage="No accounts yet"
      />

      {/* Account Detail Modal */}
      {selectedAccount && (
        <Modal
          isOpen={isDetailOpen}
          onClose={() => { setIsDetailOpen(false); setSelectedAccount(null) }}
          title={selectedAccount.name}
          size="lg"
        >
          <div className="space-y-4">
            <div className="grid grid-cols-2 gap-4 text-sm">
              <div>
                <p className="text-text-muted text-xs uppercase font-semibold mb-1">Industry</p>
                <p className="text-text-primary">{selectedAccount.industry || '—'}</p>
              </div>
              <div>
                <p className="text-text-muted text-xs uppercase font-semibold mb-1">Website</p>
                {selectedAccount.website
                  ? <a href={`https://${selectedAccount.website}`} target="_blank" rel="noreferrer" className="text-accent-primary hover:underline">{selectedAccount.website}</a>
                  : <p className="text-text-primary">—</p>}
              </div>
              <div>
                <p className="text-text-muted text-xs uppercase font-semibold mb-1">Employees</p>
                <p className="text-text-primary">{selectedAccount.employee_count?.toLocaleString() ?? '—'}</p>
              </div>
            </div>
            <div className="flex gap-2 pt-4 border-t border-bg-tertiary">
              <Button variant="danger" onClick={() => { setIsDetailOpen(false); setDeleteTarget(selectedAccount) }}>Delete Account</Button>
            </div>
          </div>
        </Modal>
      )}

      {/* Delete Confirm Modal */}
      {deleteTarget && (
        <Modal isOpen={!!deleteTarget} onClose={() => setDeleteTarget(null)} title="Delete Account">
          <div className="space-y-4">
            <p className="text-text-secondary">
              Delete <strong className="text-text-primary">"{deleteTarget.name}"</strong>? This action cannot be undone.
            </p>
            <div className="flex gap-2">
              <Button variant="danger" disabled={deleting} onClick={handleDelete}>
                {deleting ? 'Deleting…' : 'Yes, Delete'}
              </Button>
              <Button variant="secondary" onClick={() => setDeleteTarget(null)}>Cancel</Button>
            </div>
          </div>
        </Modal>
      )}

      {/* Create Account Modal */}
      <Modal isOpen={isCreateOpen} onClose={() => setIsCreateOpen(false)} title="New Account">
        <form onSubmit={handleCreate} className="space-y-4">
          <div>
            <label className="text-sm font-medium text-text-primary block mb-1">Company Name *</label>
            <input className="input w-full" required value={form.name} onChange={e => setForm(f => ({ ...f, name: e.target.value }))} />
          </div>
          <div>
            <label className="text-sm font-medium text-text-primary block mb-1">Industry</label>
            <input className="input w-full" value={form.industry} onChange={e => setForm(f => ({ ...f, industry: e.target.value }))} />
          </div>
          <div>
            <label className="text-sm font-medium text-text-primary block mb-1">Website</label>
            <input className="input w-full" value={form.website} onChange={e => setForm(f => ({ ...f, website: e.target.value }))} />
          </div>
          <div>
            <label className="text-sm font-medium text-text-primary block mb-1">Employee Count</label>
            <input className="input w-full" type="number" value={form.employee_count} onChange={e => setForm(f => ({ ...f, employee_count: e.target.value }))} />
          </div>
          <div className="flex gap-2 pt-2">
            <Button type="submit" variant="primary" disabled={creating}>{creating ? 'Saving…' : 'Create Account'}</Button>
            <Button type="button" variant="secondary" onClick={() => setIsCreateOpen(false)}>Cancel</Button>
          </div>
        </form>
      </Modal>
    </main>
  )
}
