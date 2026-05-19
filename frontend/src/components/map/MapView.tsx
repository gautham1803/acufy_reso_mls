import { useEffect, useRef } from 'react'
import maplibregl from 'maplibre-gl'
import type { MapListingPin } from '../../types'
import { useThemeStore } from '../../hooks/useThemeStore'

// CARTO basemaps — free, no API key required (only attribution).
// positron-gl-style  → light, neutral grey-on-white
// dark-matter-gl-style → near-black, warm-friendly
const CARTO_LIGHT = 'https://basemaps.cartocdn.com/gl/positron-gl-style/style.json'
const CARTO_DARK  = 'https://basemaps.cartocdn.com/gl/dark-matter-gl-style/style.json'

function formatPriceShort(price: number): string {
  if (price >= 1_000_000) return `$${(price / 1_000_000).toFixed(1)}M`
  if (price >= 1000) return `$${Math.round(price / 1000)}K`
  return `$${price}`
}

function formatRentShort(price: number): string {
  const monthly = Math.round(price / 200)
  if (monthly >= 1000) return `~$${(monthly / 1000).toFixed(1)}K/mo`
  return `~$${monthly}/mo`
}

// Shore longitude for the western edge of Lake Michigan at a given latitude.
// Returns null outside the lake's latitude range.
// Values are shifted ~0.015° inland to absorb MapTiler tile-rendering offset.
function lakeShoreLng(lat: number): number | null {
  if (lat < 41.40 || lat > 46.20) return null
  if      (lat >= 45.80) return -84.85
  else if (lat >= 45.00) return -87.10
  else if (lat >= 44.00) return -87.60
  else if (lat >= 43.00) return -87.70
  else if (lat >= 42.50) return -87.77
  else if (lat >= 42.20) return -87.74
  else if (lat >= 42.05) return -87.725
  else if (lat >= 42.00) return -87.707
  else if (lat >= 41.95) return -87.687
  else if (lat >= 41.92) return -87.672
  else if (lat >= 41.88) return -87.637
  else if (lat >= 41.84) return -87.629
  else if (lat >= 41.80) return -87.617
  else if (lat >= 41.76) return -87.592
  else if (lat >= 41.72) return -87.567
  else if (lat >= 41.60) return -87.542
  else                   return -87.530
}

function inLakeMichigan(lat: number, lng: number): boolean {
  const shore = lakeShoreLng(lat)
  return shore !== null && lng > shore
}

function filterValid(pins: MapListingPin[]): MapListingPin[] {
  return pins.filter(p =>
    p.latitude  && p.longitude &&
    p.latitude  >= 24 && p.latitude  <= 50 &&
    p.longitude >= -130 && p.longitude <= -65 &&
    !inLakeMichigan(p.latitude, p.longitude)
  )
}

function pinBounds(pins: MapListingPin[]): [[number, number], [number, number]] {
  const lngs = pins.map(p => p.longitude)
  const lats  = pins.map(p => p.latitude)
  return [
    [Math.min(...lngs), Math.min(...lats)],
    [Math.max(...lngs), Math.max(...lats)],
  ]
}

const MARKER_STYLES = `
  /* Marker wrapper — MapLibre owns its transform; do NOT animate it. */
  .price-marker {
    display: inline-block;
    line-height: 0;
    will-change: transform;
  }

  /* Inner bubble — safe to scale on hover / select. */
  .price-bubble {
    display: inline-block;
    width: fit-content;
    background: var(--bg-elevated);
    color: var(--text);
    padding: 3px 9px;
    border-radius: var(--r-full);
    font-family: var(--font-mono), monospace;
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.02em;
    cursor: pointer;
    white-space: nowrap;
    box-shadow: 0 2px 8px rgba(0,0,0,0.30);
    border: 1px solid var(--line-warm);
    transition: background 0.15s ease, transform 0.15s ease, color 0.15s ease, border-color 0.15s ease, box-shadow 0.15s ease;
    position: relative;
    line-height: 1.4;
    transform-origin: 50% 100%;  /* scale toward the tip, never away from the coord */
  }
  .price-bubble::after {
    content: '';
    position: absolute;
    bottom: -5px;
    left: 50%;
    transform: translateX(-50%);
    border: 3px solid transparent;
    border-top-color: var(--bg-elevated);
  }
  .price-bubble:hover {
    background: var(--gold-glow);
    color: var(--gold);
    transform: scale(1.12);
    z-index: 10;
  }
  .price-bubble:hover::after { border-top-color: rgba(220, 180, 100, 0.18); }
  .price-bubble.selected {
    background: var(--gold);
    color: var(--bg);
    border-color: var(--gold);
    transform: scale(1.15);
    z-index: 20;
    box-shadow: var(--shadow-gold);
  }
  .price-bubble.selected::after { border-top-color: var(--gold); }
  .maplibregl-popup-content {
    padding: 0;
    border-radius: var(--r-md);
    overflow: hidden;
    box-shadow: var(--shadow-float);
    min-width: 220px;
    background: var(--bg-elevated);
    border: 1px solid var(--line-warm);
  }
  .maplibregl-popup-close-button {
    font-size: 18px;
    padding: 6px 10px;
    color: var(--text-muted);
  }
  .maplibregl-popup-close-button:hover {
    color: var(--gold);
    background: var(--gold-glow);
  }
  .maplibregl-popup-tip { border-top-color: var(--bg-elevated) !important; }
`

const CITY_VIEWPORTS: Record<string, { center: [number, number]; zoom: number }> = {
  chicago:    { center: [-87.6500, 41.8750], zoom: 14 },
  naperville: { center: [-88.1535, 41.7508], zoom: 14 },
  joliet:     { center: [-88.0817, 41.5250], zoom: 14 },
  aurora:     { center: [-88.3201, 41.7606], zoom: 14 },
  rockford:   { center: [-89.0940, 42.2711], zoom: 14 },
  dallas:     { center: [-96.7970, 32.7767], zoom: 14 },
  austin:     { center: [-97.7431, 30.2672], zoom: 14 },
}

interface Props {
  pins: MapListingPin[]
  selectedId?: number
  onSelect: (id: number) => void
  onViewDetail: (id: number) => void
  priceMode?: 'buy' | 'rent'
  city?: string
}

export function MapView({ pins, selectedId, onSelect, onViewDetail, priceMode = 'buy', city }: Props) {
  const fmtPin        = priceMode === 'rent' ? formatRentShort : formatPriceShort
  const theme         = useThemeStore((s) => s.theme)
  const containerRef  = useRef<HTMLDivElement>(null)
  const mapRef        = useRef<maplibregl.Map | null>(null)
  const markersRef    = useRef<Map<number, { marker: maplibregl.Marker; el: HTMLElement }>>(new Map())
  const popupRef      = useRef<maplibregl.Popup | null>(null)
  const styleInjected = useRef(false)

  // Initialise map once
  useEffect(() => {
    if (!containerRef.current || mapRef.current) return
    if (!styleInjected.current) {
      const style = document.createElement('style')
      style.textContent = MARKER_STYLES
      document.head.appendChild(style)
      styleInjected.current = true
    }
    mapRef.current = new maplibregl.Map({
      container: containerRef.current,
      style: theme === 'dark' ? CARTO_DARK : CARTO_LIGHT,
      center: [-98.5795, 39.8283],
      zoom: 4,
    })
    mapRef.current.addControl(new maplibregl.NavigationControl({ showCompass: false }), 'top-right')
    return () => { mapRef.current?.remove(); mapRef.current = null }
  }, [])

  // Switch basemap when theme flips, preserving viewport and markers
  useEffect(() => {
    const map = mapRef.current
    if (!map) return
    map.setStyle(theme === 'dark' ? CARTO_DARK : CARTO_LIGHT)
  }, [theme])

  // Track when the camera was last auto-positioned. Only auto-position when
  // the city changes OR on the very first pin load. Subsequent pin refreshes
  // (filter tweaks, debounce flushes) leave the camera alone so pins do not
  // appear to "jump" while the user is interacting.
  const lastCityRef = useRef<string | undefined>(undefined)
  const cameraInitRef = useRef(false)

  // Sync pins to markers at real coordinates — INCREMENTAL DIFF.
  // Removes markers that left the set, updates labels in place, adds new ones.
  // No mass remove/add cycle on every refetch, which is what made pins flicker.
  useEffect(() => {
    const map = mapRef.current
    if (!map) return

    const valid = filterValid(pins)
    const validById = new Map(valid.map((p) => [p.id, p]))

    // Remove markers that are no longer in the result set
    for (const [id, { marker }] of markersRef.current) {
      if (!validById.has(id)) {
        marker.remove()
        markersRef.current.delete(id)
      }
    }

    // Add or update markers
    for (const pin of valid) {
      const existing = markersRef.current.get(pin.id)
      if (existing) {
        // Update label in case price changed; coords are stable, so no setLngLat
        const nextLabel = fmtPin(pin.price)
        if (existing.el.textContent !== nextLabel) existing.el.textContent = nextLabel
        continue
      }

      // Two-layer marker: outer wrapper for MapLibre's transform,
      // inner bubble for our hover/select scale — they no longer fight.
      const wrap = document.createElement('div')
      wrap.className = 'price-marker'

      const bubble = document.createElement('div')
      bubble.className = 'price-bubble'
      bubble.textContent = fmtPin(pin.price)
      wrap.appendChild(bubble)

      bubble.addEventListener('click', (e) => {
        e.stopPropagation()
        onSelect(pin.id)
        popupRef.current?.remove()
        const addrLine = pin.address
          ? `<p style="font-size:11px;color:var(--text-dim);margin:0 0 10px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:200px">${pin.address}${pin.city ? ', ' + pin.city : ''}</p>`
          : ''
        const html = `
          <div style="font-family:var(--font-body),system-ui,sans-serif;padding:14px 16px;background:var(--bg-elevated);color:var(--text);">
            <p style="font-family:var(--font-display),Georgia,serif;font-size:18px;font-weight:600;color:var(--text);margin:0 0 4px;letter-spacing:-0.01em">${fmtPin(pin.price)}</p>
            <p style="font-family:var(--font-mono),monospace;font-size:11px;color:var(--text-muted);margin:0 0 6px;text-transform:uppercase;letter-spacing:0.10em">${pin.beds ?? '—'} bd · ${pin.baths ?? '—'} ba</p>
            ${addrLine}
            <button
              onclick="window.__mapViewDetail(${pin.id})"
              style="width:100%;background:var(--gold);color:var(--bg);border:none;border-radius:var(--r-md);padding:10px 0;font-family:var(--font-mono),monospace;font-size:11px;font-weight:600;text-transform:uppercase;letter-spacing:0.12em;cursor:pointer;transition:background 0.15s;">
              View Details
            </button>
          </div>`
        popupRef.current = new maplibregl.Popup({ offset: 30, closeButton: true, maxWidth: '240px' })
          .setLngLat([pin.longitude, pin.latitude])
          .setHTML(html)
          .addTo(map)
      })

      const marker = new maplibregl.Marker({ element: wrap, anchor: 'bottom' })
        .setLngLat([pin.longitude, pin.latitude])
        .addTo(map)

      // Store the INNER bubble in `el` — selected-class manipulation targets it.
      markersRef.current.set(pin.id, { marker, el: bubble })
    }

    // Camera: only move on city change or first non-empty load
    const cityChanged = lastCityRef.current !== city
    const firstLoad = !cameraInitRef.current && valid.length > 0
    if ((cityChanged || firstLoad) && valid.length > 0) {
      lastCityRef.current = city
      cameraInitRef.current = true
      const preset = city ? CITY_VIEWPORTS[city.trim().toLowerCase()] : undefined
      if (preset) {
        map.flyTo({ center: preset.center, zoom: preset.zoom, duration: 800 })
      } else if (valid.length === 1) {
        map.flyTo({ center: [valid[0].longitude, valid[0].latitude], zoom: 15, duration: 800 })
      } else {
        map.fitBounds(pinBounds(valid), { padding: 60, maxZoom: 12, duration: 800 })
      }
    }
  }, [pins, city, fmtPin, onSelect])

  // Highlight selected marker + fly to it
  useEffect(() => {
    markersRef.current.forEach(({ el }, id) => {
      if (id === selectedId) {
        el.classList.add('selected')
        const pin = pins.find(p => p.id === id)
        if (pin && mapRef.current) {
          const map = mapRef.current
          map.flyTo({ center: [pin.longitude, pin.latitude], zoom: Math.max(map.getZoom(), 15), duration: 600 })
          popupRef.current?.remove()
          const fmtLocal = priceMode === 'rent' ? formatRentShort : formatPriceShort
          const addrLine2 = pin.address
            ? `<p style="font-size:11px;color:var(--text-dim);margin:0 0 10px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:200px">${pin.address}${pin.city ? ', ' + pin.city : ''}</p>`
            : ''
          const html = `
            <div style="font-family:var(--font-body),system-ui,sans-serif;padding:14px 16px;background:var(--bg-elevated);color:var(--text);">
              <p style="font-family:var(--font-display),Georgia,serif;font-size:18px;font-weight:600;color:var(--text);margin:0 0 4px;letter-spacing:-0.01em">${fmtLocal(pin.price)}</p>
              <p style="font-family:var(--font-mono),monospace;font-size:11px;color:var(--text-muted);margin:0 0 6px;text-transform:uppercase;letter-spacing:0.10em">${pin.beds ?? '—'} bd · ${pin.baths ?? '—'} ba</p>
              ${addrLine2}
              <button
                onclick="window.__mapViewDetail(${pin.id})"
                style="width:100%;background:var(--gold);color:var(--bg);border:none;border-radius:var(--r-md);padding:10px 0;font-family:var(--font-mono),monospace;font-size:11px;font-weight:600;text-transform:uppercase;letter-spacing:0.12em;cursor:pointer;transition:background 0.15s;">
                View Details
              </button>
            </div>`
          setTimeout(() => {
            popupRef.current = new maplibregl.Popup({ offset: 30, closeButton: true, maxWidth: '240px' })
              .setLngLat([pin.longitude, pin.latitude])
              .setHTML(html)
              .addTo(map)
          }, 650)
        }
      } else {
        el.classList.remove('selected')
      }
    })
  }, [selectedId, pins])

  useEffect(() => {
    ;(window as unknown as Record<string, unknown>).__mapViewDetail = onViewDetail
  }, [onViewDetail])

  return <div ref={containerRef} className="w-full h-full" />
}
