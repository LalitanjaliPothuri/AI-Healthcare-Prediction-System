import { Routes, Route, NavLink } from 'react-router-dom'
import Home from './pages/Home'
import Auth from './pages/Auth'
import Patient from './pages/Patient'
import Doctor from './pages/Doctor'
import Appointments from './pages/Appointments'
import EHR from './pages/EHR'
import Prediction from './pages/Prediction'
import Treatment from './pages/Treatment'
import Outcome from './pages/Outcome'
import BedForecasting from './pages/BedForecasting'
import StaffScheduling from './pages/StaffScheduling'
import Reports from './pages/Reports'
import Chatbot from './pages/Chatbot'
import Dashboards from './pages/Dashboards'
import Admin from './pages/Admin'

const navItems = [
  { path: '/', label: 'Home' },
  { path: '/auth', label: 'Auth' },
  { path: '/patient', label: 'Patient' },
  { path: '/doctor', label: 'Doctor' },
  { path: '/appointments', label: 'Appointments' },
  { path: '/ehr', label: 'EHR' },
  { path: '/prediction', label: 'Prediction' },
  { path: '/treatment', label: 'Treatment' },
  { path: '/outcome', label: 'Outcome' },
  { path: '/bed', label: 'Bed Forecasting' },
  { path: '/staff', label: 'Staff' },
  { path: '/reports', label: 'Reports' },
  { path: '/chatbot', label: 'Chatbot' },
  { path: '/dashboards', label: 'Dashboards' },
  { path: '/admin', label: 'Admin' },
]

function App() {
  return (
    <div className="app-shell">
      <aside className="sidebar">
        <h1>Healthcare AI</h1>
        {navItems.map(item => (
          <NavLink key={item.path} to={item.path} className={({ isActive }) => isActive ? 'active' : ''}>
            {item.label}
          </NavLink>
        ))}
      </aside>
      <main className="main-content">
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/auth" element={<Auth />} />
          <Route path="/patient" element={<Patient />} />
          <Route path="/doctor" element={<Doctor />} />
          <Route path="/appointments" element={<Appointments />} />
          <Route path="/ehr" element={<EHR />} />
          <Route path="/prediction" element={<Prediction />} />
          <Route path="/treatment" element={<Treatment />} />
          <Route path="/outcome" element={<Outcome />} />
          <Route path="/bed" element={<BedForecasting />} />
          <Route path="/staff" element={<StaffScheduling />} />
          <Route path="/reports" element={<Reports />} />
          <Route path="/chatbot" element={<Chatbot />} />
          <Route path="/dashboards" element={<Dashboards />} />
          <Route path="/admin" element={<Admin />} />
        </Routes>
      </main>
    </div>
  )
}

export default App
