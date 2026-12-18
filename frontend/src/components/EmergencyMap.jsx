import { useState } from 'react'
import {
  MapContainer,
  TileLayer,
  CircleMarker,
  Popup,
  Polyline
} from 'react-leaflet'

import 'leaflet/dist/leaflet.css'

const colors = {
  1: '#22c55e',
  2: '#84cc16',
  3: '#eab308',
  4: '#f97316',
  5: '#ef4444'
}

export default function EmergencyMap({
  data,
  routes = []
}) {
  const [filter, setFilter] = useState('all')

  const requests = data.requests.filter(r => {
    if (filter === 'pending')
      return r.status !== 'allocated'

    if (filter === 'critical')
      return r.severity >= 4 &&
        r.status !== 'allocated'

    return true
  })

  return (
    <section className="panel">
      <div className="section-heading">
        <div>
          <h2>Emergency Intelligence Map</h2>
          <p>Simulated emergency locations in Kanpur</p>
        </div>

        <select
          value={filter}
          onChange={e => setFilter(e.target.value)}
        >
          <option value="all">All requests</option>
          <option value="pending">Unresolved</option>
          <option value="critical">Critical</option>
        </select>
      </div>

      <MapContainer
        center={[26.4499, 80.3319]}
        zoom={12}
        style={{
          height: '460px',
          width: '100%',
          borderRadius: '12px'
        }}
      >
        <TileLayer
          attribution='&copy; OpenStreetMap contributors'
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />

        {requests.map(r => (
          <CircleMarker
            key={`request-${r.id}`}
            center={[r.latitude, r.longitude]}
            radius={r.severity >= 4 ? 6 : 4}
            pathOptions={{
              color: colors[r.severity],
              fillColor: colors[r.severity],
              fillOpacity: 0.75,
              weight: 1
            }}
          >
            <Popup>
              <strong>Request #{r.id}</strong>
              <div>Severity: {r.severity}/5</div>
              <div>People: {r.people_count}</div>
              <div>Resource: {r.resource_type}</div>
              <div>Status: {r.status}</div>
              <div>Priority: {r.priority_score}</div>
            </Popup>
          </CircleMarker>
        ))}

        {data.shelter_locations.map(s => (
          <CircleMarker
            key={`shelter-${s.id}`}
            center={[s.latitude, s.longitude]}
            radius={9}
            pathOptions={{
              color: '#0369a1',
              fillColor: '#38bdf8',
              fillOpacity: 1,
              weight: 3
            }}
          >
            <Popup>
              <strong>{s.name}</strong>
              <div>Capacity: {s.total_capacity}</div>
              <div>Available: {s.available_capacity}</div>
            </Popup>
          </CircleMarker>
        ))}

        {data.volunteer_locations.map(v => (
          <CircleMarker
            key={`volunteer-${v.id}`}
            center={[v.latitude, v.longitude]}
            radius={5}
            pathOptions={{
              color: '#9333ea',
              fillColor: '#c084fc',
              fillOpacity: 0.8
            }}
          >
            <Popup>
              Volunteer #{v.id}
              <div>Vehicle: {v.vehicle_type}</div>
              <div>
                {v.is_available ? 'Available' : 'Unavailable'}
              </div>
            </Popup>
          </CircleMarker>
        ))}

        {routes.map((route, index) => {
          const depot = route.depot

          if (!depot) return null

          const start = Array.isArray(depot)
            ? depot
            : [depot.latitude, depot.longitude]

          const points = [
            start,
            ...route.stops.map(s => [
              s.latitude,
              s.longitude
            ]),
            start
          ]

          if (!points.every(p =>
            p.length === 2 &&
            p.every(Number.isFinite)
          )) return null

          return (
            <Polyline
              key={index}
              positions={points}
              pathOptions={{
                color: '#0891b2',
                weight: 3,
                opacity: 0.7
              }}
            >
              <Popup>
                Volunteer #{route.volunteer_id}
                <div>{route.distance_km} km</div>
              </Popup>
            </Polyline>
          )
        })}
      </MapContainer>

      <div className="legend">
        <span>🔴 Severe emergency</span>
        <span>🟡 Moderate emergency</span>
        <span>🟢 Low severity</span>
        <span>🔵 Shelter</span>
        <span>🟣 Volunteer</span>
      </div>

      <p className="muted">
        Route lines represent simulated straight-line
        connections, not road navigation.
      </p>
    </section>
  )
}