import { useState } from 'react'
import Nav from './components/Nav'
import GoalsView from './views/Goals'
import ActivityView from './views/Activity'
import ToolsView from './views/Tools'
import ApprovalsView from './views/Approvals'

export default function App() {
  const [tab, setTab] = useState('goals')
  return (
    <div>
      <Nav onTab={setTab} tab={tab} />
      {tab === 'goals' && <GoalsView />}
      {tab === 'activity' && <ActivityView />}
      {tab === 'tools' && <ToolsView />}
      {tab === 'approvals' && <ApprovalsView />}
    </div>
  )
}

