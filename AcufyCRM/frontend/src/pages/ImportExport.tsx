import React from 'react'
import { Button } from '@/components/shared'
import { getAccessToken } from '@/lib/api'
import { Upload, Download } from 'lucide-react'

const API_BASE = (import.meta.env['VITE_API_BASE_URL'] as string) || 'http://localhost:8000'

const ENTITY_TYPES = ['contacts', 'accounts', 'deals'] as const
type EntityType = typeof ENTITY_TYPES[number]

export function ImportExport() {
  const [activeTab, setActiveTab] = React.useState<'import' | 'export'>('import')

  // Import state
  const [importEntity, setImportEntity] = React.useState<EntityType>('contacts')
  const [file, setFile] = React.useState<File | null>(null)
  const [importing, setImporting] = React.useState(false)
  const [importResult, setImportResult] = React.useState<any>(null)
  const [importError, setImportError] = React.useState<string | null>(null)

  // Export state
  const [exportEntity, setExportEntity] = React.useState<EntityType>('contacts')
  const [exporting, setExporting] = React.useState(false)

  const handleImport = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!file) return
    setImporting(true)
    setImportResult(null)
    setImportError(null)
    try {
      const token = await getAccessToken()
      const formData = new FormData()
      formData.append('file', file)

      // Step 1: validate
      const validateRes = await fetch(`${API_BASE}/api/v1/import/validate?entity_type=${importEntity}`, {
        method: 'POST',
        headers: { Authorization: `Bearer ${token}` },
        body: formData,
      })
      const validateData = await validateRes.json()
      if (!validateRes.ok) throw new Error(validateData.detail ?? 'Validation failed')

      // Step 2: start import
      const formData2 = new FormData()
      formData2.append('file', file)
      const startRes = await fetch(`${API_BASE}/api/v1/import/start?entity_type=${importEntity}`, {
        method: 'POST',
        headers: { Authorization: `Bearer ${token}` },
        body: formData2,
      })
      const startData = await startRes.json()
      if (!startRes.ok) throw new Error(startData.detail ?? 'Import failed')
      setImportResult(startData)
    } catch (err: any) {
      setImportError(err?.message ?? 'Import failed')
    } finally {
      setImporting(false)
    }
  }

  const handleExport = async () => {
    setExporting(true)
    try {
      const token = await getAccessToken()
      const res = await fetch(`${API_BASE}/api/v1/export/${exportEntity}`, {
        headers: { Authorization: `Bearer ${token}` },
      })
      if (!res.ok) throw new Error('Export failed')
      const blob = await res.blob()
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `${exportEntity}.csv`
      document.body.appendChild(a)
      a.click()
      document.body.removeChild(a)
      setTimeout(() => URL.revokeObjectURL(url), 1000)
    } catch (err: any) {
      alert(err?.message ?? 'Export failed')
    } finally {
      setExporting(false)
    }
  }

  return (
    <main className="p-8 bg-bg-primary min-h-screen">
      <div className="mb-6">
        <h1 className="text-3xl font-bold text-text-primary mb-2">Import / Export</h1>
        <p className="text-text-secondary">Bulk manage your contacts, accounts, and deals</p>
      </div>

      <div className="flex gap-4 border-b border-bg-tertiary mb-6">
        {(['import', 'export'] as const).map((tab) => (
          <button
            key={tab}
            onClick={() => setActiveTab(tab)}
            className={`px-4 py-2 font-medium transition-colors border-b-2 ${
              activeTab === tab ? 'border-accent-primary text-accent-primary' : 'border-transparent text-text-secondary hover:text-text-primary'
            }`}
          >
            {tab.charAt(0).toUpperCase() + tab.slice(1)}
          </button>
        ))}
      </div>

      <div className="max-w-2xl">
        {activeTab === 'import' && (
          <form onSubmit={handleImport} className="card p-8 space-y-4">
            <div className="w-16 h-16 rounded-lg bg-accent-ai/10 flex items-center justify-center mx-auto">
              <Upload className="w-8 h-8 text-accent-ai" />
            </div>
            <div>
              <label className="text-sm font-medium text-text-primary block mb-1">Entity Type</label>
              <select className="input w-full" value={importEntity} onChange={e => setImportEntity(e.target.value as EntityType)}>
                {ENTITY_TYPES.map(t => <option key={t} value={t}>{t.charAt(0).toUpperCase() + t.slice(1)}</option>)}
              </select>
            </div>
            <div>
              <label className="text-sm font-medium text-text-primary block mb-1">CSV File</label>
              <div
                className="border-2 border-dashed border-bg-tertiary rounded-lg p-8 text-center cursor-pointer hover:border-accent-primary transition-colors"
                onClick={() => document.getElementById('csv-upload')?.click()}
                onDragOver={e => e.preventDefault()}
                onDrop={e => { e.preventDefault(); const f = e.dataTransfer.files[0]; if (f) setFile(f) }}
              >
                <p className="text-sm text-accent-primary">{file ? file.name : 'Click to upload or drag and drop'}</p>
              </div>
              <input id="csv-upload" type="file" accept=".csv" className="hidden" onChange={e => setFile(e.target.files?.[0] ?? null)} />
            </div>
            <Button type="submit" variant="primary" disabled={!file || importing} className="w-full">
              {importing ? 'Importing…' : 'Import CSV'}
            </Button>
            {importResult && (
              <div className="text-sm text-green-400 bg-green-400/10 rounded p-3">
                ✓ Import complete: {importResult.created} record{importResult.created !== 1 ? 's' : ''} created
                {importResult.errors?.length > 0 && (
                  <div className="mt-1 text-yellow-400">{importResult.errors.length} row error(s)</div>
                )}
              </div>
            )}
            {importError && (
              <div className="text-sm text-red-400 bg-red-400/10 rounded p-3">✗ {importError}</div>
            )}
          </form>
        )}

        {activeTab === 'export' && (
          <div className="card p-6 space-y-4">
            <h3 className="font-semibold text-text-primary">Export Data</h3>
            <div>
              <label className="text-sm font-medium text-text-primary mb-2 block">Entity Type</label>
              <select className="input w-full" value={exportEntity} onChange={e => setExportEntity(e.target.value as EntityType)}>
                {ENTITY_TYPES.map(t => <option key={t} value={t}>{t.charAt(0).toUpperCase() + t.slice(1)}</option>)}
              </select>
            </div>
            <Button variant="primary" className="w-full" onClick={handleExport} disabled={exporting}>
              {exporting ? 'Exporting…' : <><Download className="w-3.5 h-3.5 mr-1.5 inline" /> Export as CSV</>}
            </Button>
          </div>
        )}
      </div>
    </main>
  )
}
