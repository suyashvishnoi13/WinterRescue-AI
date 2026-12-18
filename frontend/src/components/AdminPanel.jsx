import { useState, useEffect } from 'react'

import {
  ShieldCheck, PackagePlus, HousePlus,
  Users, Siren, Search, RefreshCw
} from 'lucide-react'

import {
  listShelters,
  registerShelter,
  updateShelter,
  restockResource,
  listVolunteers,
  registerVolunteer,
  updateVolunteer,
  reportEmergency,
  trackEmergency,
  listInventory
} from '../services/api'

import './AdminPanel.css'

const location = {
  latitude: 26.4499,
  longitude: 80.3319
}

function Field({
  label, type = 'text', value,
  onChange, min, max, step
}) {
  return (
    <label className="admin-field">
      <span>{label}</span>
      <input
        required
        type={type}
        value={value}
        min={min}
        max={max}
        step={step}
        onChange={e => onChange(
          type === 'number'
            ? e.target.value === ''
              ? ''
              : Number(e.target.value)
            : e.target.value
        )}
      />
    </label>
  )
}

function Select({ label, value, onChange, options }) {
  return (
    <label className="admin-field">
      <span>{label}</span>
      <select
        required
        value={value}
        onChange={e => onChange(e.target.value)}
      >
        <option value="">Select option</option>

        {options.map(option => (
          <option
            key={option.value}
            value={option.value}
          >
            {option.label}
          </option>
        ))}
      </select>
    </label>
  )
}

const options = values =>
  values.map(value => ({ value, label: value }))

export default function AdminPanel({ onUpdate }) {
  const [tab, setTab] = useState('Inventory')
  const [shelters, setShelters] = useState([])
  const [volunteers, setVolunteers] = useState([])
  const [inventory, setInventory] = useState([])
  const [busy, setBusy] = useState(false)
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')

  const [stock, setStock] = useState({
    shelter_id: '',
    resource_type: 'blanket',
    quantity: 100
  })

  const [shelter, setShelter] = useState({
    name: '',
    ngo_name: '',
    total_capacity: 50,
    ...location
  })

  const [volunteer, setVolunteer] = useState({
    name: '',
    phone: '0000000000',
    vehicle_type: 'bike',
    carrying_capacity: 10,
    ...location
  })

  const [emergency, setEmergency] = useState({
    name: '',
    phone: '0000000000',
    people_count: 1,
    severity: 3,
    resource_type: 'blanket',
    has_children: false,
    has_elderly: false,
    medical_emergency: false,
    is_simulated: true,
    ...location
  })

  const [editShelter, setEditShelter] = useState(null)
  const [trackingId, setTrackingId] = useState('')
  const [tracked, setTracked] = useState(null)

  const change = (setter, key) => value =>
    setter(previous => ({
      ...previous,
      [key]: value
    }))

  async function load() {
    const [s, v, i] = await Promise.all([
      listShelters(),
      listVolunteers(),
      listInventory()
    ])

    setShelters(s)
    setVolunteers(v)
    setInventory(i.inventory || [])
  }

  useEffect(() => {
    load().catch(() =>
      setError('Unable to load management data.')
    )
  }, [])

  async function execute(action, success) {
    setBusy(true)
    setMessage('')
    setError('')

    try {
      const result = await action()

      setMessage(
        typeof success === 'function'
          ? success(result)
          : success
      )

      await load()
      if (onUpdate) await onUpdate()

    } catch (e) {
      const detail = e.response?.data?.detail

      setError(
        typeof detail === 'string'
          ? detail
          : detail
            ? JSON.stringify(detail)
            : e.message || 'Operation failed.'
      )
    } finally {
      setBusy(false)
    }
  }

  function submit(event, action, success) {
    event.preventDefault()
    execute(action, success)
  }

  const tabs = [
    ['Inventory', PackagePlus],
    ['Shelters', HousePlus],
    ['Volunteers', Users],
    ['Report Emergency', Siren],
    ['Track Request', Search]
  ]

  const shelterOptions = shelters.map(s => ({
    value: s.id,
    label: `${s.name} (#${s.id})`
  }))

  function coordinates(data, setter) {
    return (
      <>
        <Field
          label="Latitude"
          type="number"
          min={-90}
          max={90}
          step="any"
          value={data.latitude}
          onChange={change(setter, 'latitude')}
        />

        <Field
          label="Longitude"
          type="number"
          min={-180}
          max={180}
          step="any"
          value={data.longitude}
          onChange={change(setter, 'longitude')}
        />
      </>
    )
  }

  return (
    <div className="admin-container">

      <section className="panel admin-banner">
        <ShieldCheck size={36} color="#22d3ee" />

        <div>
          <h2>Admin Control Center</h2>
          <p>Manage emergency response operations</p>
          <small>
            Demonstration mode · Unrestricted access
          </small>
        </div>

        <button
          disabled={busy}
          onClick={() => execute(load, 'Data refreshed')}
        >
          <RefreshCw size={16} />
          Refresh
        </button>
      </section>

      <div className="admin-tabs">
        {tabs.map(([name, Icon]) => (
          <button
            key={name}
            className={tab === name ? 'primary' : ''}
            onClick={() => {
              setTab(name)
              setError('')
              setMessage('')
            }}
          >
            <Icon size={18} />
            {name}
          </button>
        ))}
      </div>

      {message && (
        <div className="success-box">{message}</div>
      )}

      {error && (
        <div className="error-box">{error}</div>
      )}

      {tab === 'Inventory' && (
        <>
          <section className="panel">
            <h2>Restock Resources</h2>

            <form
              className="admin-form"
              onSubmit={e => submit(
                e,
                () => restockResource({
                  ...stock,
                  shelter_id: Number(stock.shelter_id)
                }),
                'Inventory updated successfully.'
              )}
            >
              <Select
                label="Select Shelter"
                value={stock.shelter_id}
                onChange={change(setStock, 'shelter_id')}
                options={shelterOptions}
              />

              <Select
                label="Resource Type"
                value={stock.resource_type}
                onChange={change(setStock, 'resource_type')}
                options={options([
                  'blanket', 'food', 'medical'
                ])}
              />

              <Field
                label="Quantity to Add"
                type="number"
                min={1}
                max={100000}
                value={stock.quantity}
                onChange={change(setStock, 'quantity')}
              />

              <button className="primary" disabled={busy}>
                Add Resources
              </button>
            </form>
          </section>

          <section className="panel">
            <h2>Current Inventory</h2>

            <div className="table-scroll">
              <table>
                <thead>
                  <tr>
                    <th>Shelter</th>
                    <th>Resource</th>
                    <th>Quantity</th>
                  </tr>
                </thead>

                <tbody>
                  {inventory.map(item => (
                    <tr key={item.inventory_id}>
                      <td>{item.shelter_name}</td>
                      <td>{item.resource_type}</td>
                      <td style={{
                        color: item.quantity <= 5
                          ? '#fb7185'
                          : '#4ade80'
                      }}>
                        {item.quantity}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>
        </>
      )}

      {tab === 'Shelters' && (
        <>
          <section className="panel">
            <h2>Register New Shelter</h2>

            <form
              className="admin-form"
              onSubmit={e => submit(
                e,
                () => registerShelter(shelter),
                r => `Shelter #${r.id} registered.`
              )}
            >
              <Field
                label="Shelter Name"
                value={shelter.name}
                onChange={change(setShelter, 'name')}
              />

              <Field
                label="NGO Name"
                value={shelter.ngo_name}
                onChange={change(setShelter, 'ngo_name')}
              />

              <Field
                label="Total Capacity"
                type="number"
                min={1}
                value={shelter.total_capacity}
                onChange={change(
                  setShelter, 'total_capacity'
                )}
              />

              {coordinates(shelter, setShelter)}

              <button className="primary" disabled={busy}>
                Register Shelter
              </button>
            </form>
          </section>

          {editShelter && (
            <section className="panel">
              <h2>Edit {editShelter.name}</h2>

              <form
                className="admin-form"
                onSubmit={e => submit(
                  e,
                  () => updateShelter(editShelter.id, {
                    total_capacity: editShelter.total_capacity,
                    is_active: editShelter.is_active
                  }),
                  'Shelter updated successfully.'
                )}
              >
                <Field
                  label="Total Capacity"
                  type="number"
                  min={1}
                  value={editShelter.total_capacity}
                  onChange={change(
                    setEditShelter, 'total_capacity'
                  )}
                />

                <label className="admin-check">
                  <input
                    type="checkbox"
                    checked={editShelter.is_active}
                    onChange={e => change(
                      setEditShelter, 'is_active'
                    )(e.target.checked)}
                  />
                  Active Shelter
                </label>

                <button className="primary" disabled={busy}>
                  Save Changes
                </button>

                <button
                  type="button"
                  onClick={() => setEditShelter(null)}
                >
                  Close
                </button>
              </form>
            </section>
          )}

          <section className="panel">
            <h2>Registered Shelters ({shelters.length})</h2>

            <div className="table-scroll">
              <table>
                <thead>
                  <tr>
                    <th>Name</th>
                    <th>NGO</th>
                    <th>Capacity</th>
                    <th>Available</th>
                    <th>Status</th>
                    <th>Action</th>
                  </tr>
                </thead>

                <tbody>
                  {shelters.map(s => (
                    <tr key={s.id}>
                      <td>{s.name}</td>
                      <td>{s.ngo_name}</td>
                      <td>{s.total_capacity}</td>
                      <td>{s.available_capacity}</td>
                      <td>
                        {s.is_active ? 'Active' : 'Inactive'}
                      </td>
                      <td>
                        <button
                          onClick={() => setEditShelter({...s})}
                        >
                          Edit
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>
        </>
      )}

      {tab === 'Volunteers' && (
        <>
          <section className="panel">
            <h2>Register New Volunteer</h2>

            <form
              className="admin-form"
              onSubmit={e => submit(
                e,
                () => registerVolunteer(volunteer),
                r => `Volunteer #${r.id} registered.`
              )}
            >
              <Field
                label="Volunteer Name"
                value={volunteer.name}
                onChange={change(setVolunteer, 'name')}
              />

              <Field
                label="Demo Phone Number"
                value={volunteer.phone}
                onChange={change(setVolunteer, 'phone')}
              />

              <Select
                label="Vehicle Type"
                value={volunteer.vehicle_type}
                onChange={change(
                  setVolunteer, 'vehicle_type'
                )}
                options={options([
                  'walking', 'bike', 'car', 'van'
                ])}
              />

              <Field
                label="Carrying Capacity"
                type="number"
                min={1}
                value={volunteer.carrying_capacity}
                onChange={change(
                  setVolunteer, 'carrying_capacity'
                )}
              />

              {coordinates(volunteer, setVolunteer)}

              <button className="primary" disabled={busy}>
                Register Volunteer
              </button>
            </form>
          </section>

          <section className="panel">
            <h2>
              Registered Volunteers ({volunteers.length})
            </h2>

            <div className="table-scroll">
              <table>
                <thead>
                  <tr>
                    <th>Name</th>
                    <th>Vehicle</th>
                    <th>Capacity</th>
                    <th>Status</th>
                    <th>Action</th>
                  </tr>
                </thead>

                <tbody>
                  {volunteers.map(v => (
                    <tr key={v.id}>
                      <td>{v.name}</td>
                      <td>{v.vehicle_type}</td>
                      <td>{v.carrying_capacity}</td>
                      <td>
                        {v.is_available
                          ? 'Available'
                          : 'Unavailable'}
                      </td>

                      <td>
                        <button
                          disabled={busy}
                          onClick={() => execute(
                            () => updateVolunteer(
                              v.id, !v.is_available
                            ),
                            'Volunteer availability updated.'
                          )}
                        >
                          {v.is_available
                            ? 'Mark Unavailable'
                            : 'Mark Available'}
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>
        </>
      )}

      {tab === 'Report Emergency' && (
        <section className="panel">
          <h2>Report New Emergency</h2>

          <p className="muted">
            Simulation only. Use fictional personal details.
            No actual emergency services are contacted.
          </p>

          <form
            className="admin-form"
            onSubmit={e => submit(
              e,
              () => reportEmergency(emergency),
              r => {
                setTrackingId(String(r.id))
                return `Emergency #${r.id} registered.
                Priority score: ${r.priority_score}.
                Save the request ID for tracking.`
              }
            )}
          >
            <Field
              label="Citizen Name"
              value={emergency.name}
              onChange={change(setEmergency, 'name')}
            />

            <Field
              label="Demo Phone Number"
              value={emergency.phone}
              onChange={change(setEmergency, 'phone')}
            />

            <Field
              label="People Affected"
              type="number"
              min={1}
              max={100}
              value={emergency.people_count}
              onChange={change(
                setEmergency, 'people_count'
              )}
            />

            <Field
              label="Severity (1–5)"
              type="number"
              min={1}
              max={5}
              value={emergency.severity}
              onChange={change(setEmergency, 'severity')}
            />

            <Select
              label="Required Resource"
              value={emergency.resource_type}
              onChange={change(
                setEmergency, 'resource_type'
              )}
              options={options([
                'shelter', 'blanket', 'food', 'medical'
              ])}
            />

            {coordinates(emergency, setEmergency)}

            {[
              ['has_children', 'Children Present'],
              ['has_elderly', 'Elderly Present'],
              ['medical_emergency', 'Medical Emergency']
            ].map(([key, label]) => (
              <label className="admin-check" key={key}>
                <input
                  type="checkbox"
                  checked={emergency[key]}
                  onChange={e => change(
                    setEmergency, key
                  )(e.target.checked)}
                />
                {label}
              </label>
            ))}

            <button className="primary" disabled={busy}>
              Submit Emergency Request
            </button>
          </form>
        </section>
      )}

      {tab === 'Track Request' && (
        <section className="panel">
          <h2>Track Emergency Request</h2>

          <form
            className="admin-form"
            onSubmit={e => {
              setTracked(null)

              submit(
                e,
                async () => {
                  const result = await trackEmergency(
                    trackingId
                  )

                  setTracked(result)
                  return result
                },
                'Request found.'
              )
            }}
          >
            <Field
              label="Request ID"
              type="number"
              min={1}
              value={trackingId}
              onChange={value => {
                setTrackingId(value)
                setTracked(null)
              }}
            />

            <button className="primary" disabled={busy}>
              Track Request
            </button>
          </form>

          {tracked && (
            <div className="admin-tracking">
              <h3>Request #{tracked.id}</h3>
              <p>Resource: {tracked.resource_type}</p>
              <p>People: {tracked.people_count}</p>
              <p>Severity: {tracked.severity}/5</p>
              <p>Priority: {tracked.priority_score}</p>
              <strong>Status: {tracked.status}</strong>
              <p className="muted">
                Allocation does not mean physical delivery.
              </p>
            </div>
          )}
        </section>
      )}

    </div>
  )
}