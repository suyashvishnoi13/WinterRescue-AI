import { useState, useEffect } from 'react'

import {
  Snowflake, LayoutDashboard, Map, ListOrdered,
  House, Package, Truck, Bot, ChartNoAxesCombined,
  RefreshCw, AlertTriangle, Users, Activity,
  CheckCircle2, Play, Menu, LoaderCircle,
  ShieldCheck, Smartphone, Clock, Inbox
} from 'lucide-react'

import {
  ResponsiveContainer,
  BarChart, Bar, XAxis, YAxis,
  Tooltip, CartesianGrid, Cell
} from 'recharts'

import EmergencyMap from './components/EmergencyMap'
import AIChat from './components/AIChat'
import AdminPanel from './components/AdminPanel'
import EmergencyPortal from './components/EmergencyPortal'

import {
  getDashboard,
  refreshPriority,
  allocateShelters,
  allocateInventory,
  optimizeRoutes,
  comparePriority,
  generateSimulation
} from './services/api'


// ==========================================
// NAVIGATION
// ==========================================

const navigation = [
  ['Overview', LayoutDashboard],
  ['Incoming Requests', Inbox],
  ['Emergency Map', Map],
  ['Priority Queue', ListOrdered],
  ['Shelters', House],
  ['Inventory', Package],
  ['Volunteer Routes', Truck],
  ['AI Assistant', Bot],
  ['Analytics', ChartNoAxesCombined],
  ['Admin Access', ShieldCheck]
]

const severityColors = [
  '#22c55e',
  '#84cc16',
  '#eab308',
  '#f97316',
  '#ef4444'
]

const severityLabels = [
  'Low',
  'Moderate',
  'High',
  'Very High',
  'Critical'
]

const resourceLabels = {
  shelter: 'Shelter',
  blanket: 'Blankets',
  food: 'Food',
  medical: 'Medical Help'
}

const inputStyle = {
  padding: '11px',
  background: '#111c2e',
  color: '#ffffff',
  border: '1px solid #334155',
  borderRadius: '8px'
}


// ==========================================
// METRIC CARD
// ==========================================

function Metric({ label, value, icon: Icon, color }) {
  return (
    <div className="metric">

      <div className="metric-top">
        <span>{label}</span>
        <Icon size={20} color={color} />
      </div>

      <strong style={{ color }}>
        {value}
      </strong>

    </div>
  )
}


// ==========================================
// SEVERITY CHART
// ==========================================

function SeverityChart({ data }) {
  return (
    <section className="panel">

      <h2>Emergency Severity Distribution</h2>

      <p className="muted">
        Number of requests by severity level
      </p>

      <ResponsiveContainer width="100%" height={260}>

        <BarChart data={data.severity_distribution}>

          <CartesianGrid
            stroke="#253247"
            strokeDasharray="3 3"
          />

          <XAxis
            dataKey="severity"
            stroke="#94a3b8"
          />

          <YAxis stroke="#94a3b8" />

          <Tooltip
            contentStyle={{
              background: '#111c2e',
              border: '1px solid #334155',
              color: '#fff'
            }}
          />

          <Bar dataKey="count" radius={[5, 5, 0, 0]}>

            {data.severity_distribution.map((_, i) => (
              <Cell
                key={i}
                fill={severityColors[i]}
              />
            ))}

          </Bar>

        </BarChart>

      </ResponsiveContainer>

    </section>
  )
}


// ==========================================
// INCOMING REQUESTS DASHBOARD
// ==========================================

function IncomingRequests({
  data,
  connected,
  lastUpdated,
  compact = false,
  onViewAll
}) {

  const [filter, setFilter] = useState('all')
  const [order, setOrder] = useState('latest')
  const [search, setSearch] = useState('')
  const [severityFilter, setSeverityFilter] = useState('all')

  const requests = [...(data.requests || [])]

  const pending = requests.filter(
    r => r.status === 'pending'
  ).length

  const allocated = requests.filter(
    r => r.status === 'allocated'
  ).length

  const critical = requests.filter(
    r => r.severity >= 4 &&
      r.status !== 'allocated'
  ).length

  // Original arrival sequence based on request ID.

  const arrivalOrder = [...requests].sort(
    (a, b) => a.id - b.id
  )

  const sequenceMap = new globalThis.Map(
    arrivalOrder.map((r, index) => [
      r.id,
      index + 1
    ])
  )

  const query = search
    .trim()
    .toLowerCase()
    .replace(/^#/, '')

  const filtered = requests
    .filter(r => {

      if (filter === 'critical') {
        return r.severity >= 4 &&
          r.status !== 'allocated'
      }

      if (filter === 'partial') {
        return r.status === 'partial' ||
          r.status === 'partially_allocated'
      }

      if (filter !== 'all') {
        return r.status === filter
      }

      return true

    })
    .filter(r => {

      if (severityFilter === 'all') {
        return true
      }

      return r.severity === Number(severityFilter)

    })
    .filter(r => {

      const resource =
        resourceLabels[r.resource_type] ||
        r.resource_type ||
        ''

      return (
        String(r.id).includes(query) ||
        resource.toLowerCase().includes(query) ||
        String(r.resource_type || '')
          .toLowerCase()
          .includes(query)
      )

    })
    .sort((a, b) =>
      order === 'latest'
        ? b.id - a.id
        : a.id - b.id
    )

  const visibleRequests = compact
    ? filtered.slice(0, 5)
    : filtered

  return (
    <section className="panel">

      <div className="section-heading">

        <div>

          <h2>
            {compact
              ? 'Latest Incoming Requests'
              : 'Incoming Emergency Requests'}
          </h2>

          <p className="muted">
            Emergency requests displayed in arrival order.
          </p>

        </div>

        <div>

          <strong
            style={{
              color: connected
                ? '#4ade80'
                : '#fb7185'
            }}
          >
            {connected
              ? '● LIVE'
              : '● OFFLINE'}
          </strong>

          {lastUpdated && (
            <p
              style={{
                fontSize: 11,
                color: '#94a3b8'
              }}
            >
              Updated: {lastUpdated.toLocaleTimeString()}
            </p>
          )}

        </div>

      </div>


      {!compact && (

        <>

          <div
            className="metrics-grid"
            style={{ marginTop: 20 }}
          >

            <Metric
              label="Total Requests"
              value={requests.length}
              icon={Inbox}
              color="#38bdf8"
            />

            <Metric
              label="Pending Requests"
              value={pending}
              icon={Clock}
              color="#fbbf24"
            />

            <Metric
              label="Allocated Requests"
              value={allocated}
              icon={CheckCircle2}
              color="#4ade80"
            />

            <Metric
              label="Critical Unresolved"
              value={critical}
              icon={AlertTriangle}
              color="#ef4444"
            />

          </div>


          {/* SEARCH AND FILTERS */}

          <div
            className="actions"
            style={{
              margin: '20px 0',
              display: 'flex',
              flexWrap: 'wrap',
              gap: 12
            }}
          >

            <input
              style={inputStyle}
              placeholder="Search ID or assistance"
              value={search}
              onChange={e => setSearch(e.target.value)}
            />

            <select
              style={inputStyle}
              value={filter}
              onChange={e => setFilter(e.target.value)}
            >

              <option value="all">
                All Requests
              </option>

              <option value="pending">
                Pending
              </option>

              <option value="critical">
                Critical Unresolved
              </option>

              <option value="allocated">
                Allocated
              </option>

              <option value="partial">
                Partially Allocated
              </option>

            </select>

            <select
              style={inputStyle}
              value={severityFilter}
              onChange={e =>
                setSeverityFilter(e.target.value)
              }
            >

              <option value="all">
                All Severity Levels
              </option>

              {severityLabels.map((label, i) => (

                <option key={i} value={i + 1}>
                  {i + 1} - {label}
                </option>

              ))}

            </select>

            <select
              style={inputStyle}
              value={order}
              onChange={e => setOrder(e.target.value)}
            >

              <option value="latest">
                Latest First
              </option>

              <option value="oldest">
                Oldest First (FIFO)
              </option>

            </select>

          </div>

        </>

      )}


      {/* REQUEST TABLE */}

      <div
        className="table-scroll"
        style={{
          maxHeight: compact ? 350 : 650,
          overflow: 'auto',
          marginTop: 15
        }}
      >

        <table>

          <thead
            style={{
              position: 'sticky',
              top: 0,
              background: '#111c2e',
              zIndex: 1
            }}
          >

            <tr>

              <th>Sequence</th>
              <th>Request ID</th>
              <th>Required Assistance</th>
              <th>Severity</th>
              <th>People</th>
              <th>Priority Score</th>

              {!compact && (
                <th>Location</th>
              )}

              <th>Status</th>

            </tr>

          </thead>

          <tbody>

            {visibleRequests.map(r => (

              <tr key={r.id}>

                <td>
                  {sequenceMap.get(r.id)}
                </td>

                <td>

                  <strong style={{ color: '#38bdf8' }}>
                    #{r.id}
                  </strong>

                </td>

                <td>

                  {resourceLabels[r.resource_type] ||
                    r.resource_type}

                </td>

                <td>

                  <span
                    style={{
                      color: severityColors[r.severity - 1],
                      fontWeight: 700,
                      whiteSpace: 'nowrap'
                    }}
                  >

                    {r.severity}/5
                    {' - '}
                    {severityLabels[r.severity - 1]}

                  </span>

                </td>

                <td>
                  {r.people_count}
                </td>

                <td>

                  <strong>
                    {r.priority_score}
                  </strong>

                </td>

                {!compact && (

                  <td>

                    {r.latitude != null &&
                     r.longitude != null
                      ? `${Number(r.latitude).toFixed(4)}, ${Number(r.longitude).toFixed(4)}`
                      : 'Unavailable'}

                  </td>

                )}

                <td>

                  <span
                    style={{
                      display: 'inline-block',
                      padding: '5px 10px',
                      borderRadius: 20,
                      fontSize: 12,
                      fontWeight: 600,
                      whiteSpace: 'nowrap',
                      textTransform: 'capitalize',

                      color:
                        r.status === 'allocated'
                          ? '#4ade80'
                          : r.status === 'pending'
                            ? '#fbbf24'
                            : '#38bdf8',

                      background:
                        r.status === 'allocated'
                          ? '#14532d55'
                          : r.status === 'pending'
                            ? '#78350f55'
                            : '#0c4a6e55'
                    }}
                  >

                    {String(r.status || 'unknown')
                      .replace(/_/g, ' ')}

                  </span>

                </td>

              </tr>

            ))}

          </tbody>

        </table>

        {!visibleRequests.length && (

          <p style={{ padding: 20 }}>
            No matching emergency requests found.
          </p>

        )}

      </div>


      <div
        style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          flexWrap: 'wrap',
          gap: 12,
          marginTop: 18
        }}
      >

        <p className="muted">

          Showing {visibleRequests.length} of
          {' '}{requests.length} requests.

          {' · '}

          {connected
            ? 'Automatic refresh enabled'
            : 'Waiting for backend'}

        </p>

        {compact && (

          <button
            className="primary"
            onClick={onViewAll}
          >

            <Inbox size={17} />

            View All Requests

          </button>

        )}

      </div>

    </section>
  )
}


// ==========================================
// INVENTORY PANEL
// ==========================================

function InventoryPanel({ data }) {
  return (
    <section className="panel">

      <h2>Resource Inventory</h2>

      <p className="muted">
        {data.inventory.total_units} units remaining
      </p>

      {Object.entries(data.inventory.resources)
        .map(([name, quantity]) => (

          <div
            className="inventory-row"
            key={name}
          >

            <span className="capitalize">
              {name}
            </span>

            <strong>
              {quantity} units
            </strong>

          </div>

        ))}

      {(data.inventory.alerts || []).map(alert => (

        <div
          className="warning-box"
          key={alert.resource}
        >

          <AlertTriangle size={19} />

          <div>

            <strong>
              {alert.resource} shortage
            </strong>

            <p>
              {alert.recommendation}
            </p>

          </div>

        </div>

      ))}

      <p className="muted">

        Out-of-stock records:
        {' '}{data.inventory.out_of_stock_records}

        {' · '}

        Low-stock records:
        {' '}{data.inventory.low_stock_records}

      </p>

    </section>
  )
}


// ==========================================
// PRIORITY QUEUE
// ==========================================

function PriorityTable({ data }) {
  return (
    <section className="panel">

      <h2>Emergency Priority Queue</h2>

      <p className="muted">
        Top 50 unresolved requests ranked by priority
      </p>

      <div className="table-scroll">

        <table>

          <thead>

            <tr>
              <th>Rank</th>
              <th>Request</th>
              <th>Severity</th>
              <th>Priority</th>
              <th>People</th>
              <th>Resource</th>
              <th>Status</th>
            </tr>

          </thead>

          <tbody>

            {data.priority_queue.map((r, index) => (

              <tr key={r.id}>

                <td>{index + 1}</td>

                <td>#{r.id}</td>

                <td>

                  <span
                    style={{
                      color: severityColors[r.severity - 1]
                    }}
                  >

                    {r.severity}/5

                  </span>

                </td>

                <td>{r.priority_score}</td>

                <td>{r.people_count}</td>

                <td>
                  {resourceLabels[r.resource_type] ||
                    r.resource_type}
                </td>

                <td>{r.status}</td>

              </tr>

            ))}

          </tbody>

        </table>

        {!data.priority_queue.length && (
          <p>No unresolved requests.</p>
        )}

      </div>

    </section>
  )
}


// ==========================================
// SHELTERS PANEL
// ==========================================

function SheltersPanel({ data }) {
  return (
    <section className="panel">

      <h2>Shelter Capacity</h2>

      <p className="muted">

        {data.shelters.reserved_capacity} reserved /

        {' '}{data.shelters.total_capacity} total spaces

      </p>

      <div className="shelter-grid">

        {data.shelter_locations.map(s => {

          const reserved =
            s.total_capacity - s.available_capacity

          const percentage = s.total_capacity
            ? reserved / s.total_capacity * 100
            : 0

          return (

            <div
              className="shelter-card"
              key={s.id}
            >

              <House size={22} color="#38bdf8" />

              <h3>{s.name}</h3>

              <p>
                {s.available_capacity} spaces available
              </p>

              <p
                style={{
                  color: s.is_active
                    ? '#4ade80'
                    : '#fb7185'
                }}
              >

                {s.is_active ? 'Active' : 'Inactive'}

              </p>

              <div className="progress-track">

                <div
                  style={{
                    width: `${percentage}%`,
                    background: percentage >= 100
                      ? '#ef4444'
                      : '#22d3ee'
                  }}
                />

              </div>

              <small>

                {reserved}/{s.total_capacity} reserved

              </small>

            </div>

          )
        })}

      </div>

    </section>
  )
}


// ==========================================
// SEPARATE CITIZEN AND ADMIN INTERFACES
// ==========================================

export default function App() {

  const path =
    window.location.pathname.replace(/\/+$/, '')

  if (path === '/emergency') {
    return <EmergencyPortal />
  }

  return <AdminDashboard />
}


// ==========================================
// ADMIN DASHBOARD
// ==========================================

function AdminDashboard() {

  const [page, setPage] = useState('Overview')
  const [data, setData] = useState(null)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [busy, setBusy] = useState('')
  const [routes, setRoutes] = useState(null)
  const [comparison, setComparison] = useState(null)
  const [menuOpen, setMenuOpen] = useState(false)

  const [lastUpdated, setLastUpdated] = useState(null)
  const [connected, setConnected] = useState(false)

  async function load() {

    const result = await getDashboard()

    setData(result)
    setError('')
    setConnected(true)
    setLastUpdated(new Date())

    return result

  }


  // ==========================================
  // AUTOMATIC SYNCHRONIZATION
  // ==========================================

  useEffect(() => {

    if (busy) return

    let active = true
    let timer

    async function synchronize() {

      try {

        const result = await getDashboard()

        if (!active) return

        setData(result)
        setError('')
        setConnected(true)
        setLastUpdated(new Date())

      } catch {

        if (!active) return

        setConnected(false)

        setError(
          'Backend connection unavailable. Retrying automatically...'
        )

      } finally {

        if (active) {
          timer = setTimeout(synchronize, 5000)
        }

      }

    }

    synchronize()

    return () => {

      active = false
      clearTimeout(timer)

    }

  }, [busy])


  // ==========================================
  // DASHBOARD ACTIONS
  // ==========================================

  async function execute(label, action, callback) {

    if (busy) return

    setBusy(label)
    setNotice('')
    setError('')

    try {

      const result = await action()

      if (callback) {
        callback(result)
      }

      if (label !== 'Refresh') {
        await load()
      }

      setNotice(`${label} completed successfully.`)

    } catch (e) {

      const detail = e.response?.data?.detail

      if (!e.response) {
        setConnected(false)
      }

      setError(
        typeof detail === 'string'
          ? detail
          : detail
            ? JSON.stringify(detail)
            : `${label} failed. Check backend logs.`
      )

    } finally {

      setBusy('')

    }

  }

  async function handleAdminUpdate() {

    setRoutes(null)
    setComparison(null)
    setNotice('')

    await load()

  }

  function resetSimulation() {

    if (!window.confirm(
      'Reset all simulation data? This will also delete ' +
      'manually registered demo emergencies, shelters, ' +
      'volunteers, inventory and allocations.'
    )) return

    execute(
      'Simulation reset',
      generateSimulation,
      () => {
        setRoutes(null)
        setComparison(null)
      }
    )

  }

  function navigate(name) {

    setPage(name)
    setMenuOpen(false)
    setNotice('')

  }

  function openCitizenPortal() {

    window.open(
      '/emergency',
      '_blank',
      'noopener,noreferrer'
    )

  }


  return (
    <div className="app-layout">


      {/* SIDEBAR */}

      <aside
        className={`sidebar ${menuOpen ? 'open' : ''}`}
      >

        <div className="brand">

          <Snowflake size={30} color="#22d3ee" />

          <div>

            <strong>WinterRescue AI</strong>

            <small>
              Emergency Command Center
            </small>

          </div>

        </div>

        <div className="nav-label">
          WORKSPACE
        </div>

        {navigation.map(([name, Icon]) => (

          <button
            key={name}
            className={`nav-item ${page === name ? 'active' : ''}`}
            onClick={() => navigate(name)}
          >

            <Icon
              size={19}
              color={
                name === 'Admin Access'
                  ? '#22d3ee'
                  : name === 'Incoming Requests'
                    ? '#4ade80'
                    : undefined
              }
            />

            {name}

            {name === 'Incoming Requests' && data && (

              <span
                style={{
                  marginLeft: 'auto',
                  background: '#164e63',
                  color: '#67e8f9',
                  borderRadius: 12,
                  padding: '2px 7px',
                  fontSize: 11
                }}
              >

                {data.emergencies.pending_requests}

              </span>

            )}

          </button>

        ))}


        {/* CITIZEN PORTAL */}

        <div
          className="nav-label"
          style={{ marginTop: 20 }}
        >

          CITIZEN SERVICES

        </div>

        <button
          className="nav-item"
          onClick={openCitizenPortal}
        >

          <Smartphone size={19} color="#4ade80" />

          Open Citizen Portal

        </button>


        {/* SIDEBAR STATUS */}

        <div className="sidebar-footer">

          <span
            className="status-dot"
            style={{
              background: connected
                ? '#22c55e'
                : '#ef4444'
            }}
          />

          Simulation Environment

          <small>
            AWS Strands · OR-Tools
          </small>

          <small
            style={{
              color: connected
                ? '#4ade80'
                : '#fb7185'
            }}
          >

            {connected
              ? 'Live synchronization active'
              : 'Backend disconnected'}

          </small>

        </div>

      </aside>


      {/* MAIN CONTENT */}

      <main className="main-content">


        {/* HEADER */}

        <header className="topbar">

          <div className="flex items-center gap-3">

            <button
              className="mobile-menu"
              onClick={() => setMenuOpen(!menuOpen)}
            >

              <Menu />

            </button>

            <div>

              <h1>{page}</h1>

              <p>
                Kanpur Cold-Wave Response System
              </p>

            </div>

          </div>

          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: 12,
              flexWrap: 'wrap'
            }}
          >

            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: 7,
                fontSize: 12,
                color: connected
                  ? '#4ade80'
                  : '#fb7185'
              }}
            >

              <span
                style={{
                  width: 9,
                  height: 9,
                  borderRadius: '50%',
                  background: connected
                    ? '#22c55e'
                    : '#ef4444'
                }}
              />

              {connected
                ? busy ? 'BUSY' : 'LIVE'
                : 'OFFLINE'}

            </div>

            {lastUpdated && (

              <small
                style={{
                  color: '#94a3b8',
                  fontSize: 11
                }}
              >

                Updated: {lastUpdated.toLocaleTimeString()}

              </small>

            )}

            <button
              disabled={!!busy}
              onClick={() => execute('Refresh', load)}
            >

              <RefreshCw size={17} />

              Refresh

            </button>

          </div>

        </header>


        {/* NOTIFICATIONS */}

        {error && (

          <div className="error-box">
            {error}
          </div>

        )}

        {notice && (

          <div className="success-box">
            {notice}
          </div>

        )}

        {busy && (

          <div className="success-box">

            <LoaderCircle
              size={18}
              className="animate-spin"
            />

            {busy} in progress...

          </div>

        )}

        {!data && (

          <div className="loading-screen">

            {error
              ? 'Backend unavailable. Reconnecting...'
              : 'Loading dashboard...'}

          </div>

        )}


        {data && (

          <>


            {/* OVERVIEW */}

            {page === 'Overview' && (

              <>

                <div className="metrics-grid">

                  <Metric
                    label="Total Requests"
                    value={data.emergencies.total_requests}
                    icon={Activity}
                    color="#38bdf8"
                  />

                  <Metric
                    label="Fully Allocated"
                    value={data.emergencies.fully_allocated_requests}
                    icon={CheckCircle2}
                    color="#4ade80"
                  />

                  <Metric
                    label="Pending Requests"
                    value={data.emergencies.pending_requests}
                    icon={ListOrdered}
                    color="#fbbf24"
                  />

                  <Metric
                    label="Critical Unresolved"
                    value={data.emergencies.critical_unfulfilled_requests}
                    icon={AlertTriangle}
                    color="#fb7185"
                  />

                  <Metric
                    label="People Affected"
                    value={data.emergencies.total_people}
                    icon={Users}
                    color="#c084fc"
                  />

                  <Metric
                    label="Allocation Rate"
                    value={`${data.emergencies.request_fulfillment_percentage}%`}
                    icon={Activity}
                    color="#22d3ee"
                  />

                  <Metric
                    label="Shelter Spaces Available"
                    value={data.shelters.available_capacity}
                    icon={House}
                    color="#38bdf8"
                  />

                  <Metric
                    label="Available Volunteers"
                    value={data.volunteers.available}
                    icon={Truck}
                    color="#4ade80"
                  />

                </div>


                {/* LATEST INCOMING REQUESTS */}

                <IncomingRequests
                  data={data}
                  connected={connected}
                  lastUpdated={lastUpdated}
                  compact={true}
                  onViewAll={() =>
                    navigate('Incoming Requests')
                  }
                />


                {/* CITIZEN PORTAL */}

                <section className="panel">

                  <div className="section-heading">

                    <div>

                      <h2>Citizen Emergency Portal</h2>

                      <p className="muted">

                        Citizens can submit emergency requests
                        and track their allocation status.
                        New requests appear automatically
                        on this dashboard.

                      </p>

                    </div>

                    <button
                      className="primary"
                      onClick={openCitizenPortal}
                    >

                      <Smartphone size={18} />

                      Open Citizen Portal

                    </button>

                  </div>

                  <div
                    style={{
                      color: connected
                        ? '#4ade80'
                        : '#fb7185',
                      fontSize: 13,
                      marginTop: 10
                    }}
                  >

                    {connected
                      ? '● Connected · Refresh every 5 seconds when idle'
                      : '● Waiting for backend connection'}

                  </div>

                </section>


                {/* SIMULATION CONTROLS */}

                <section className="panel">

                  <h2>Simulation Controls</h2>

                  <div className="actions">

                    <button
                      disabled={!!busy}
                      onClick={resetSimulation}
                    >

                      <RefreshCw size={16} />

                      Reset Simulation

                    </button>

                    <button
                      disabled={!!busy}
                      onClick={() =>
                        execute(
                          'Priority refresh',
                          refreshPriority,
                          () => setComparison(null)
                        )
                      }
                    >

                      Refresh Priorities

                    </button>

                    <button
                      disabled={!!busy}
                      className="primary"
                      onClick={() =>
                        execute(
                          'Shelter allocation',
                          allocateShelters,
                          () => {
                            setRoutes(null)
                            setComparison(null)
                          }
                        )
                      }
                    >

                      <Play size={16} />

                      Allocate Shelters

                    </button>

                    <button
                      disabled={!!busy}
                      className="primary"
                      onClick={() =>
                        execute(
                          'Inventory allocation',
                          allocateInventory,
                          () => {
                            setRoutes(null)
                            setComparison(null)
                          }
                        )
                      }
                    >

                      <Play size={16} />

                      Allocate Inventory

                    </button>

                    <button
                      disabled={!!busy}
                      onClick={() => navigate('Admin Access')}
                    >

                      <ShieldCheck size={17} />

                      Admin Access

                    </button>

                  </div>

                </section>


                {/* CHARTS AND INVENTORY */}

                <div className="two-columns">

                  <SeverityChart data={data} />

                  <InventoryPanel data={data} />

                </div>

                <EmergencyMap
                  data={data}
                  routes={routes?.routes || []}
                />

              </>

            )}


            {/* COMPLETE INCOMING REQUESTS PAGE */}

            {page === 'Incoming Requests' && (

              <IncomingRequests
                data={data}
                connected={connected}
                lastUpdated={lastUpdated}
              />

            )}


            {/* EMERGENCY MAP */}

            {page === 'Emergency Map' && (

              <EmergencyMap
                data={data}
                routes={routes?.routes || []}
              />

            )}


            {/* PRIORITY QUEUE */}

            {page === 'Priority Queue' && (

              <>

                <section className="panel">

                  <div className="section-heading">

                    <div>

                      <h2>Priority-Based Scheduling</h2>

                      <p className="muted">

                        Requests ranked by urgency rather
                        than arrival sequence.

                      </p>

                    </div>

                    <button
                      disabled={!!busy}
                      onClick={() =>
                        execute(
                          'Priority refresh',
                          refreshPriority,
                          () => setComparison(null)
                        )
                      }
                    >

                      <RefreshCw size={17} />

                      Refresh Priorities

                    </button>

                  </div>

                </section>

                <PriorityTable data={data} />

              </>

            )}


            {/* SHELTERS */}

            {page === 'Shelters' && (

              <>

                <section className="panel">

                  <div className="section-heading">

                    <div>

                      <h2>Shelter Management</h2>

                      <p>

                        Register shelters and update capacity
                        through the Admin Control Center.

                      </p>

                    </div>

                    <button
                      className="primary"
                      onClick={() => navigate('Admin Access')}
                    >

                      <ShieldCheck size={17} />

                      Manage Shelters

                    </button>

                  </div>

                </section>

                <SheltersPanel data={data} />

              </>

            )}


            {/* INVENTORY */}

            {page === 'Inventory' && (

              <>

                <section className="panel">

                  <div className="section-heading">

                    <div>

                      <h2>Inventory Management</h2>

                      <p>

                        Restock blankets, food and
                        medical supplies.

                      </p>

                    </div>

                    <button
                      className="primary"
                      onClick={() => navigate('Admin Access')}
                    >

                      <Package size={17} />

                      Update Inventory

                    </button>

                  </div>

                </section>

                <InventoryPanel data={data} />

              </>

            )}


            {/* VOLUNTEER ROUTES */}

            {page === 'Volunteer Routes' && (

              <>

                <section className="panel">

                  <div className="section-heading">

                    <div>

                      <h2>Volunteer Route Optimization</h2>

                      <p>

                        OR-Tools capacitated vehicle routing

                      </p>

                    </div>

                    <div className="actions">

                      <button
                        disabled={!!busy}
                        onClick={() => navigate('Admin Access')}
                      >

                        <Users size={17} />

                        Manage Volunteers

                      </button>

                      <button
                        className="primary"
                        disabled={!!busy}
                        onClick={() =>
                          execute(
                            'Route optimization',
                            optimizeRoutes,
                            setRoutes
                          )
                        }
                      >

                        Optimize Routes

                      </button>

                    </div>

                  </div>

                  {routes && (

                    <>

                      <div className="metrics-grid">

                        <Metric
                          label="Routes"
                          value={routes.total_routes}
                          icon={Truck}
                          color="#38bdf8"
                        />

                        <Metric
                          label="Assigned Stops"
                          value={routes.assigned_deliveries}
                          icon={CheckCircle2}
                          color="#4ade80"
                        />

                        <Metric
                          label="Unassigned Stops"
                          value={routes.unassigned_deliveries}
                          icon={AlertTriangle}
                          color="#fbbf24"
                        />

                        <Metric
                          label="Total Distance"
                          value={`${routes.total_distance_km} km`}
                          icon={Map}
                          color="#c084fc"
                        />

                        <Metric
                          label="Distance Improvement"
                          value={`${routes.distance_improvement_percentage}%`}
                          icon={Activity}
                          color="#4ade80"
                        />

                      </div>

                      <p className="muted">

                        Routes reflect the last optimization.
                        Run optimization again after new allocations.

                      </p>

                    </>

                  )}

                  <p className="muted">

                    Route planning only.
                    Volunteers are not dispatched.

                  </p>

                </section>

                <EmergencyMap
                  data={data}
                  routes={routes?.routes || []}
                />

              </>

            )}


            {/* AI ASSISTANT */}

            <div hidden={page !== 'AI Assistant'}>

              <AIChat />

            </div>


            {/* ANALYTICS */}

            {page === 'Analytics' && (

              <>

                <SeverityChart data={data} />

                <section className="panel">

                  <h2>Algorithm Performance</h2>

                  <button
                    className="primary"
                    disabled={!!busy}
                    onClick={() =>
                      execute(
                        'Priority comparison',
                        comparePriority,
                        setComparison
                      )
                    }
                  >

                    Compare FCFS vs Priority Scheduling

                  </button>

                  {comparison && (

                    <>

                      <p className="muted">

                        Results reflect the last comparison.

                      </p>

                      <pre className="result-json">

                        {JSON.stringify(comparison, null, 2)}

                      </pre>

                    </>

                  )}

                  {routes && (

                    <div className="inventory-row">

                      <span>
                        Route distance improvement
                      </span>

                      <strong>

                        {routes.distance_improvement_percentage}%

                      </strong>

                    </div>

                  )}

                </section>

              </>

            )}


            {/* ADMIN ACCESS */}

            {page === 'Admin Access' && (

              <AdminPanel
                onUpdate={handleAdminUpdate}
              />

            )}

          </>

        )}


        {/* FOOTER */}

        <footer>

          WinterRescue AI · Winter Hacks 2026 · Simulated Data Only

        </footer>

      </main>

    </div>
  )
}