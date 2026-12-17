import React from "react";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { AuthProvider } from "./contexts/AuthContext";
import { ToastProvider } from "./contexts/ToastContext";
import { ToastContainer } from "./components/ui/ToastContainer";
import { DashboardLayout } from "./layouts/DashboardLayout";
import { ProtectedRoute } from "./routes/ProtectedRoute";
import { ROLES } from "./constants/roles";

import { LoginPage } from "./pages/LoginPage";
import { RegisterPage } from "./pages/RegisterPage";
import { DashboardPage } from "./pages/DashboardPage";
import { SubmitComplaintPage } from "./pages/SubmitComplaintPage";
import { ComplaintsListPage } from "./pages/ComplaintsListPage";
import { ComplaintDetailPage } from "./pages/ComplaintDetailPage";
import { FieldOperationsPage } from "./pages/FieldOperationsPage";
import { ResolutionsReviewPage } from "./pages/ResolutionsReviewPage";
import { DepartmentsPage } from "./pages/DepartmentsPage";
import { LocationsPage } from "./pages/LocationsPage";
import { UsersManagementPage } from "./pages/UsersManagementPage";
import { SLAConfigPage } from "./pages/SLAConfigPage";
import { AnalyticsPage } from "./pages/AnalyticsPage";
import { MapOverviewPage } from "./pages/MapOverviewPage";
import { NotificationsPage } from "./pages/NotificationsPage";
import { GrievanceReviewPage } from "./pages/GrievanceReviewPage";
import { AuditLogsPage } from "./pages/AuditLogsPage";
import { ProfilePage } from "./pages/ProfilePage";

function AppShell({ allowedRoles, children }) {
  return (
    <ProtectedRoute allowedRoles={allowedRoles}>
      <DashboardLayout>{children}</DashboardLayout>
    </ProtectedRoute>
  );
}

export default function App() {
  return (
    <ToastProvider>
      <AuthProvider>
        <BrowserRouter>
          <Routes>
            <Route path="/login" element={<LoginPage />} />
            <Route path="/register" element={<RegisterPage />} />

            <Route
              path="/dashboard"
              element={
                <AppShell>
                  <DashboardPage />
                </AppShell>
              }
            />
            <Route
              path="/complaints"
              element={
                <AppShell>
                  <ComplaintsListPage />
                </AppShell>
              }
            />
            <Route
              path="/complaints/new"
              element={
                <AppShell allowedRoles={[ROLES.CITIZEN]}>
                  <SubmitComplaintPage />
                </AppShell>
              }
            />
            <Route
              path="/complaints/:id"
              element={
                <AppShell>
                  <ComplaintDetailPage />
                </AppShell>
              }
            />
            <Route
              path="/field-operations"
              element={
                <AppShell allowedRoles={[ROLES.FIELD_OFFICER, ROLES.SUPER_ADMIN]}>
                  <FieldOperationsPage />
                </AppShell>
              }
            />
            <Route
              path="/resolutions"
              element={
                <AppShell
                  allowedRoles={[
                    ROLES.DEPARTMENT_ADMIN,
                    ROLES.MUNICIPAL_ADMIN,
                    ROLES.SUPER_ADMIN,
                  ]}
                >
                  <ResolutionsReviewPage />
                </AppShell>
              }
            />
            <Route
              path="/reviews"
              element={
                <AppShell allowedRoles={[ROLES.GRIEVANCE_REVIEWER, ROLES.SUPER_ADMIN]}>
                  <GrievanceReviewPage />
                </AppShell>
              }
            />
            <Route
              path="/map"
              element={
                <AppShell>
                  <MapOverviewPage />
                </AppShell>
              }
            />
            <Route
              path="/analytics"
              element={
                <AppShell
                  allowedRoles={[
                    ROLES.DEPARTMENT_ADMIN,
                    ROLES.MUNICIPAL_ADMIN,
                    ROLES.SUPER_ADMIN,
                  ]}
                >
                  <AnalyticsPage />
                </AppShell>
              }
            />
            <Route
              path="/departments"
              element={
                <AppShell allowedRoles={[ROLES.MUNICIPAL_ADMIN, ROLES.SUPER_ADMIN]}>
                  <DepartmentsPage />
                </AppShell>
              }
            />
            <Route
              path="/locations"
              element={
                <AppShell allowedRoles={[ROLES.SUPER_ADMIN]}>
                  <LocationsPage />
                </AppShell>
              }
            />
            <Route
              path="/users"
              element={
                <AppShell allowedRoles={[ROLES.MUNICIPAL_ADMIN, ROLES.SUPER_ADMIN]}>
                  <UsersManagementPage />
                </AppShell>
              }
            />
            <Route
              path="/sla"
              element={
                <AppShell
                  allowedRoles={[
                    ROLES.DEPARTMENT_ADMIN,
                    ROLES.MUNICIPAL_ADMIN,
                    ROLES.SUPER_ADMIN,
                  ]}
                >
                  <SLAConfigPage />
                </AppShell>
              }
            />
            <Route
              path="/audit-logs"
              element={
                <AppShell allowedRoles={[ROLES.SUPER_ADMIN]}>
                  <AuditLogsPage />
                </AppShell>
              }
            />
            <Route
              path="/notifications"
              element={
                <AppShell>
                  <NotificationsPage />
                </AppShell>
              }
            />
            <Route
              path="/profile"
              element={
                <AppShell>
                  <ProfilePage />
                </AppShell>
              }
            />

            <Route path="*" element={<Navigate to="/dashboard" replace />} />
          </Routes>
          <ToastContainer />
        </BrowserRouter>
      </AuthProvider>
    </ToastProvider>
  );
}
