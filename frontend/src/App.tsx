import React from "react";
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { AuthProvider, useAuth } from "./context/AuthContext";

// Public Pages
import LandingPage from "./pages/LandingPage";
import LoginPage from "./pages/LoginPage";
import RegisterPage from "./pages/RegisterPage";
import ResetPasswordPage from "./pages/ResetPasswordPage";

// Citizen Experience
import CitizenLayout from "./layouts/CitizenLayout";
import CitizenDashboard from "./pages/citizen/Dashboard";
import ChatbotPage from "./pages/citizen/Chatbot";
import CitizenComplaints from "./pages/citizen/Complaints";
import ComplaintDetail from "./pages/citizen/ComplaintDetail";
import CitizenNotifications from "./pages/citizen/Notifications";
import CitizenProfile from "./pages/citizen/Profile";

// Admin Experience
import AdminLayout from "./layouts/AdminLayout";
import AdminDashboard from "./pages/admin/Dashboard";
import AdminComplaints from "./pages/admin/Complaints";
import AdminComplaintDetail from "./pages/admin/ComplaintDetail";
import AdminDepartments from "./pages/admin/Departments";
import AdminOfficers from "./pages/admin/Officers";
import AdminMapView from "./pages/admin/MapView";
import AdminAnalytics from "./pages/admin/Analytics";

// Officer Experience
import OfficerLayout from "./layouts/OfficerLayout";
import OfficerDashboard from "./pages/officer/Dashboard";
import OfficerProfile from "./pages/officer/Profile";

// Loader Spinner
import { Loader2 } from "lucide-react";

// Route Guard for authenticated users
const ProtectedRoute: React.FC<{ children: React.ReactElement }> = ({ children }) => {
  const { user, loading } = useAuth();
  
  if (loading) {
    return (
      <div className="min-h-screen bg-brand-bg flex flex-col items-center justify-center gap-2">
        <Loader2 className="animate-spin text-brand-primary" size={32} />
        <p className="text-sm text-brand-textSecondary font-semibold">Validating session...</p>
      </div>
    );
  }
  
  if (!user) {
    return <Navigate to="/login" replace />;
  }
  return children;
};

// Route Guard for role validation
const RoleGuard: React.FC<{ allowedRoles: string[]; children: React.ReactElement }> = ({
  allowedRoles,
  children,
}) => {
  const { user } = useAuth();

  if (!user || !allowedRoles.includes(user.role)) {
    // Redirect unauthorized roles back to default landing or corresponding portal
    if (user?.role === "ADMIN" || user?.role === "SUPER_ADMIN") {
      return <Navigate to="/admin" replace />;
    } else if (user?.role === "OFFICER") {
      return <Navigate to="/officer" replace />;
    } else if (user?.role === "CITIZEN") {
      return <Navigate to="/citizen" replace />;
    }
    return <Navigate to="/login" replace />;
  }
  return children;
};

function AppRoutes() {
  return (
    <Routes>
      {/* Public Landing Routes */}
      <Route path="/" element={<LandingPage />} />
      <Route path="/login" element={<LoginPage />} />
      <Route path="/register" element={<RegisterPage />} />
      <Route path="/reset-password" element={<ResetPasswordPage />} />

      {/* Citizen Guarded Routes */}
      <Route
        path="/citizen"
        element={
          <ProtectedRoute>
            <RoleGuard allowedRoles={["CITIZEN"]}>
              <CitizenLayout />
            </RoleGuard>
          </ProtectedRoute>
        }
      >
        <Route index element={<CitizenDashboard />} />
        <Route path="chat" element={<ChatbotPage />} />
        <Route path="complaints" element={<CitizenComplaints />} />
        <Route path="complaints/:id" element={<ComplaintDetail />} />
        <Route path="notifications" element={<CitizenNotifications />} />
        <Route path="profile" element={<CitizenProfile />} />
      </Route>

      {/* Admin Guarded Routes */}
      <Route
        path="/admin"
        element={
          <ProtectedRoute>
            <RoleGuard allowedRoles={["ADMIN", "SUPER_ADMIN"]}>
              <AdminLayout />
            </RoleGuard>
          </ProtectedRoute>
        }
      >
        <Route index element={<AdminDashboard />} />
        <Route path="complaints" element={<AdminComplaints />} />
        <Route path="complaints/:id" element={<AdminComplaintDetail />} />
        <Route path="departments" element={<AdminDepartments />} />
        <Route path="officers" element={<AdminOfficers />} />
        <Route path="map" element={<AdminMapView />} />
        <Route path="analytics" element={<AdminAnalytics />} />
      </Route>

      {/* Officer Guarded Routes */}
      <Route
        path="/officer"
        element={
          <ProtectedRoute>
            <RoleGuard allowedRoles={["OFFICER"]}>
              <OfficerLayout />
            </RoleGuard>
          </ProtectedRoute>
        }
      >
        <Route index element={<OfficerDashboard />} />
        <Route path="profile" element={<OfficerProfile />} />
      </Route>

      {/* Default Catch-all */}
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}

export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <AppRoutes />
      </AuthProvider>
    </BrowserRouter>
  );
}
