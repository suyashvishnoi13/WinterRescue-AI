import { useState, useEffect } from 'react'
import {
  Snowflake, House, BedDouble, Utensils,
  HeartPulse, MapPin, Search, CheckCircle,
  LoaderCircle
} from 'lucide-react'

import {
  reportEmergency,
  trackEmergency
} from '../services/api'

import './EmergencyPortal.css'

const resources = [
  { value: 'shelter', label: 'Shelter', Icon: House },
  { value: 'blanket', label: 'Blankets', Icon: BedDouble },
  { value: 'food', label: 'Food', Icon: Utensils },
  { value: 'medical', label: 'Medical Help', Icon: HeartPulse }
]

export default function EmergencyPortal() {
  const [form, setForm] = useState({
    name: '',
    phone: '',
    latitude: 26.4499,
    longitude: 80.3319,
    people_count: 1,
    severity: 3,
    resource_type: 'blanket',
    has_children: false,
    has_elderly: false,
    medical_emergency: false,
    is_simulated: true
  })

  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState(null)
  const [trackingId, setTrackingId] = useState('')
  const [tracked, setTracked] = useState(null)
  const [locationStatus, setLocationStatus] =
    useState('Default demo location: Kanpur')

  function update(key, value) {
    setForm(previous => ({
      ...previous,
      [key]: value
    }))
  }

  function detectLocation() {
    if (!navigator.geolocation) {
      setLocationStatus('Location detection unavailable.')
      return
    }

    setLocationStatus('Detecting location...')

    navigator.geolocation.getCurrentPosition(
      position => {
        setForm(previous => ({
          ...previous,
          latitude: position.coords.latitude,
          longitude: position.coords.longitude
        }))

        setLocationStatus('Location detected successfully.')
      },
      () => {
        setLocationStatus(
          'Location unavailable. Using current form coordinates.'
        )
      },
      { timeout: 10000 }
    )
  }

  async function submitRequest(event) {
    event.preventDefault()

    setBusy(true)
    setError('')
    setSuccess(null)

    try {
      const result = await reportEmergency({
        ...form,
        medical_emergency:
          form.medical_emergency ||
          form.resource_type === 'medical'
      })

      setSuccess(result)
      setTrackingId(String(result.id))
      setTracked(null)

    } catch (e) {
      const detail = e.response?.data?.detail

      setError(
        typeof detail === 'string'
          ? detail
          : 'Unable to submit request. Check the backend.'
      )
    } finally {
      setBusy(false)
    }
  }

  async function trackRequest(event) {
    event.preventDefault()

    setError('')
    setTracked(null)

    try {
      const result = await trackEmergency(trackingId)
      setTracked(result)
    } catch {
      setError('Request not found or backend unavailable.')
    }
  }

  useEffect(() => {
    if (!tracked?.id) return

    const timer = setInterval(async () => {
      try {
        const result = await trackEmergency(tracked.id)
        setTracked(result)
      } catch {
        // Retain the last available status.
      }
    }, 5000)

    return () => clearInterval(timer)
  }, [tracked?.id])

  return (
    <div className="citizen-page">

      <header className="citizen-header">
        <Snowflake size={42} />

        <h1>WinterRescue AI</h1>

        <h2>Stay Warm. Stay Safe.</h2>

        <p>Cold-wave emergency assistance portal</p>
      </header>

      <main className="citizen-container">

        <div className="citizen-demo">
          Simulation only. Use fictional names and contact
          details. This portal does not dispatch real help.
        </div>

        <form
          className="citizen-card"
          onSubmit={submitRequest}
        >
          <h2>What assistance do you need?</h2>

          <div className="citizen-resources">
            {resources.map(({ value, label, Icon }) => (
              <button
                type="button"
                key={value}
                className={
                  form.resource_type === value
                    ? 'resource-option selected'
                    : 'resource-option'
                }
                onClick={() =>
                  update('resource_type', value)
                }
              >
                <Icon size={32} />
                <span>{label}</span>
              </button>
            ))}
          </div>

          <label>Full Name</label>

          <input
            required
            placeholder="Enter demo name"
            value={form.name}
            onChange={e => update('name', e.target.value)}
          />

          <label>Contact Number</label>

          <input
            required
            type="tel"
            placeholder="Enter fictional mobile number"
            value={form.phone}
            onChange={e => update('phone', e.target.value)}
          />

          <div className="citizen-grid">

            <div>
              <label>People Affected</label>

              <input
                required
                type="number"
                min="1"
                max="100"
                value={form.people_count}
                onChange={e =>
                  update('people_count', Number(e.target.value))
                }
              />
            </div>

            <div>
              <label>Emergency Severity</label>

              <select
                value={form.severity}
                onChange={e =>
                  update('severity', Number(e.target.value))
                }
              >
                <option value={1}>Low</option>
                <option value={2}>Moderate</option>
                <option value={3}>High</option>
                <option value={4}>Very High</option>
                <option value={5}>Critical</option>
              </select>
            </div>

          </div>

          <button
            type="button"
            className="location-button"
            onClick={detectLocation}
          >
            <MapPin size={20} />
            Detect My Location
          </button>

          <p className="location-status">
            {locationStatus}
          </p>

          <div className="citizen-grid">

            <div>
              <label>Latitude</label>

              <input
                type="number"
                step="any"
                min="-90"
                max="90"
                required
                value={form.latitude}
                onChange={e =>
                  update('latitude', Number(e.target.value))
                }
              />
            </div>

            <div>
              <label>Longitude</label>

              <input
                type="number"
                step="any"
                min="-180"
                max="180"
                required
                value={form.longitude}
                onChange={e =>
                  update('longitude', Number(e.target.value))
                }
              />
            </div>

          </div>

          <h3>Additional Information</h3>

          {[
            ['has_children', 'Children present'],
            ['has_elderly', 'Elderly people present'],
            ['medical_emergency', 'Medical emergency']
          ].map(([key, label]) => (
            <label className="citizen-checkbox" key={key}>
              <input
                type="checkbox"
                checked={form[key]}
                onChange={e => update(key, e.target.checked)}
              />

              {label}
            </label>
          ))}

          <button
            type="submit"
            className="emergency-submit"
            disabled={busy}
          >
            {busy && <LoaderCircle size={20} />}
            {busy ? 'Submitting...' : 'Request Emergency Help'}
          </button>

          {success && (
            <div className="citizen-success">

              <CheckCircle size={30} />

              <h3>Request Submitted Successfully</h3>

              <p>Request ID: #{success.id}</p>

              <p>Priority Score: {success.priority_score}</p>

              <p>Your request has been recorded.</p>

              <button
                type="button"
                onClick={event => trackRequest(event)}
              >
                Track This Request
              </button>

            </div>
          )}

        </form>

        <form
          className="citizen-card"
          onSubmit={trackRequest}
        >
          <h2>Track My Request</h2>

          <input
            type="number"
            min="1"
            required
            placeholder="Enter your request ID"
            value={trackingId}
            onChange={e => setTrackingId(e.target.value)}
          />

          <button className="track-button">
            <Search size={19} />
            Track Request
          </button>

          {tracked && (
            <div className="tracking-result">

              <h3>Request #{tracked.id}</h3>

              <p>
                Status: <strong>{tracked.status}</strong>
              </p>

              <p>Resource: {tracked.resource_type}</p>

              <p>People: {tracked.people_count}</p>

              <p>Priority: {tracked.priority_score}</p>

              <small>
                Status updates automatically every 5 seconds.
                Allocation does not mean delivery.
              </small>

            </div>
          )}

        </form>

        {error && (
          <div className="citizen-error">{error}</div>
        )}

      </main>

      <footer className="citizen-footer">
        WinterRescue AI · Emergency Assistance Simulation
      </footer>

    </div>
  )
}