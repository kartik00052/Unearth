import { BrowserRouter, Navigate, Route, Routes } from 'react-router'
import { ProtectedRoute } from './ProtectedRoute'
import { AppShell } from './shell/AppShell'
import { LoginPage } from '../features/auth/pages/LoginPage'
import { HomePage } from '../features/home/pages/HomePage'
import { SourcesPage } from '../features/sources/pages/SourcesPage'
import { UploadPage } from '../features/upload/pages/UploadPage'
import { ProfilePage } from '../features/profile/pages/ProfilePage'
import { ReviewPage } from '../features/review/pages/ReviewPage'
import { ToolsPage } from '../features/tools/pages/ToolsPage'
import { PoliciesPage } from '../features/policies/pages/PoliciesPage'
import { DriftPage } from '../features/drift/pages/DriftPage'
import { LineagePage } from '../features/lineage/pages/LineagePage'
import { AuditPage } from '../features/audit/pages/AuditPage'

export function Router() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route
          path="/app"
          element={
            <ProtectedRoute>
              <AppShell />
            </ProtectedRoute>
          }
        >
          <Route index element={<HomePage />} />
          <Route path="add-data" element={<UploadPage />} />
          <Route path="sources" element={<SourcesPage />} />
          <Route path="profile" element={<ProfilePage />} />
          <Route path="review" element={<ReviewPage />} />
          <Route path="tools" element={<ToolsPage />} />
          <Route path="policies" element={<PoliciesPage />} />
          <Route path="drift" element={<DriftPage />} />
          <Route path="lineage" element={<LineagePage />} />
          <Route path="audit" element={<AuditPage />} />
        </Route>
        <Route path="/" element={<Navigate to="/app" replace />} />
        <Route path="*" element={<Navigate to="/app" replace />} />
      </Routes>
    </BrowserRouter>
  )
}
