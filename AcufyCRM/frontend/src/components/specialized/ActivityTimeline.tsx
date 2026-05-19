import React from 'react'
import { useQueryClient } from '@tanstack/react-query'
import type { Activity } from '@/types'
import { api } from '@/lib/api'
import { Phone, Mail, MessageSquare, Users, FileText, Bot, CheckCircle2, ClipboardList, Pencil, Trash2, Sparkles } from 'lucide-react'

const ACTIVITY_ICON_MAP: Record<string, React.ElementType> = {
  call:         Phone,
  email:        Mail,
  sms:          MessageSquare,
  meeting:      Users,
  note:         FileText,
  ai_generated: Bot,
  task:         CheckCircle2,
}

interface ActivityTimelineProps {
  activities: Activity[]
  onActivityClick?: (activity: Activity) => void
  queryKey?: string[]
}

export function ActivityTimeline({ activities, onActivityClick, queryKey = ['activities'] }: ActivityTimelineProps) {
  const [expandedId, setExpandedId] = React.useState<string | null>(null)
  const [editingId, setEditingId] = React.useState<string | null>(null)
  const [editSubject, setEditSubject] = React.useState('')
  const [editBody, setEditBody] = React.useState('')
  const [saving, setSaving] = React.useState(false)
  const queryClient = useQueryClient()

  const handleDelete = async (id: string) => {
    if (!confirm('Delete this activity?')) return
    try {
      await api.delete(`/api/v1/activities/${id}`)
      await queryClient.invalidateQueries({ queryKey })
    } catch (err) {
      console.error('Delete activity error', err)
    }
  }

  const handleEditSave = async (id: string) => {
    setSaving(true)
    try {
      await api.put(`/api/v1/activities/${id}`, { subject: editSubject, body: editBody || null })
      await queryClient.invalidateQueries({ queryKey })
      setEditingId(null)
    } catch (err) {
      console.error('Edit activity error', err)
    } finally {
      setSaving(false)
    }
  }

  return (
    <div className="card p-4">
      {activities.length === 0 ? (
        <div className="text-center py-8">
          <p className="text-sm text-text-muted">No activities</p>
        </div>
      ) : (
        <div className="space-y-4">
          {activities.map((activity, idx) => {
            const IconComp = ACTIVITY_ICON_MAP[activity.type] ?? ClipboardList
            return (
              <div key={activity.id} className="relative">
                {idx < activities.length - 1 && (
                  <div className="absolute left-5 top-12 w-0.5 h-8 bg-bg-tertiary" />
                )}

                <div className="flex gap-4 group">
                  {/* Icon */}
                  <div className="flex-shrink-0 relative">
                    <div className="w-10 h-10 rounded-full bg-bg-tertiary flex items-center justify-center">
                      <IconComp size={16} className="text-text-secondary" />
                    </div>
                    {activity.is_ai_generated && (
                      <div
                        className="absolute -top-1 -right-1 w-4 h-4 rounded-full bg-accent-ai flex items-center justify-center"
                        title="AI Generated"
                      >
                        <Sparkles size={9} className="text-white" />
                      </div>
                    )}
                  </div>

                  {/* Content */}
                  <div className="flex-1 min-w-0">
                    {editingId === activity.id ? (
                      <div className="space-y-2">
                        <input
                          className="input w-full text-sm"
                          value={editSubject}
                          onChange={e => setEditSubject(e.target.value)}
                          placeholder="Subject"
                        />
                        <textarea
                          className="input w-full text-sm h-16"
                          value={editBody}
                          onChange={e => setEditBody(e.target.value)}
                          placeholder="Notes (optional)"
                        />
                        <div className="flex gap-2">
                          <button
                            onClick={() => handleEditSave(activity.id)}
                            disabled={saving}
                            className="px-3 py-1 text-xs bg-accent-primary text-white rounded hover:bg-accent-primary/80 disabled:opacity-50"
                          >
                            {saving ? 'Saving…' : 'Save'}
                          </button>
                          <button
                            onClick={() => setEditingId(null)}
                            className="px-3 py-1 text-xs bg-bg-tertiary text-text-secondary rounded hover:bg-bg-secondary"
                          >
                            Cancel
                          </button>
                        </div>
                      </div>
                    ) : (
                      <div
                        className="cursor-pointer"
                        onClick={() => {
                          setExpandedId(expandedId === activity.id ? null : activity.id)
                          onActivityClick?.(activity)
                        }}
                      >
                        <div className="flex items-start justify-between mb-1">
                          <div className="flex-1 min-w-0 mr-2">
                            <p className="font-semibold text-text-primary text-sm truncate">
                              {activity.subject || activity.type.charAt(0).toUpperCase() + activity.type.slice(1)}
                            </p>
                            <p className="text-xs text-text-muted">
                              {new Date(activity.created_at).toLocaleString()}
                            </p>
                          </div>
                          <div className="flex items-center gap-2 flex-shrink-0">
                            <span className="badge badge-ai text-xs">{activity.type}</span>
                            <div className="hidden group-hover:flex items-center gap-1">
                              <button
                                onClick={e => {
                                  e.stopPropagation()
                                  setEditingId(activity.id)
                                  setEditSubject(activity.subject || '')
                                  setEditBody((activity as any).body || '')
                                }}
                                className="p-1 text-text-muted hover:text-accent-primary rounded transition-colors"
                                title="Edit"
                              >
                                <Pencil size={13} />
                              </button>
                              <button
                                onClick={e => {
                                  e.stopPropagation()
                                  handleDelete(activity.id)
                                }}
                                className="p-1 text-text-muted hover:text-accent-danger rounded transition-colors"
                                title="Delete"
                              >
                                <Trash2 size={13} />
                              </button>
                            </div>
                          </div>
                        </div>

                        {(activity as any).body && (
                          <div>
                            {expandedId === activity.id ? (
                              <p className="text-sm text-text-secondary mt-2 whitespace-pre-wrap">
                                {(activity as any).body}
                              </p>
                            ) : (
                              <p className="text-sm text-text-secondary mt-2 line-clamp-2">
                                {(activity as any).body}
                              </p>
                            )}
                            {(activity as any).body?.length > 100 && (
                              <button
                                onClick={e => {
                                  e.stopPropagation()
                                  setExpandedId(expandedId === activity.id ? null : activity.id)
                                }}
                                className="text-xs text-accent-primary hover:text-accent-primary/80 mt-1"
                              >
                                {expandedId === activity.id ? 'Show less' : 'Show more'}
                              </button>
                            )}
                          </div>
                        )}
                      </div>
                    )}
                  </div>
                </div>
              </div>
            )
          })}
        </div>
      )}
    </div>
  )
}
