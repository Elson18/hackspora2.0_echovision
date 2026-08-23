import React from "react";
import { Link, Outlet, useLocation, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import {
  LayoutDashboard,
  ShieldAlert,
  Building2,
  Users,
  Map,
  BarChart3,
  LogOut,
  ShieldCheck,
  Menu,
  X
} from "lucide-react";

export const AdminLayout: React.FC = () => {
  const { user, logoutUser } = useAuth();
  const location = useLocation();
  const navigate = useNavigate();
  const [mobileMenuOpen, setMobileMenuOpen] = React.useState(false);

  const navLinks = [
    { name: "Dashboard", path: "/admin", icon: <LayoutDashboard size={20} /> },
    { name: "Complaints", path: "/admin/complaints", icon: <ShieldAlert size={20} /> },
    { name: "Departments", path: "/admin/departments", icon: <Building2 size={20} /> },
    { name: "Officers", path: "/admin/officers", icon: <Users size={20} /> },
    { name: "Issue Map", path: "/admin/map", icon: <Map size={20} /> },
    { name: "Analytics", path: "/admin/analytics", icon: <BarChart3 size={20} /> },
  ];

  const handleLogout = () => {
    logoutUser();
    navigate("/login");
  };

  return (
    <div className="min-h-screen bg-brand-bg flex flex-col md:flex-row">
      {/* Sidebar - Desktop */}
      <aside className="hidden md:flex flex-col w-64 bg-white border-r border-brand-border shrink-0">
        <div className="p-6 border-b border-brand-border flex items-center gap-2">
          <ShieldCheck className="text-brand-primary" size={28} />
          <span className="font-bold text-lg text-brand-textPrimary tracking-tight">AdminPortal</span>
        </div>
        
        <nav className="flex-1 p-4 space-y-1">
          {navLinks.map((link) => {
            const isActive = location.pathname === link.path;
            return (
              <Link
                key={link.path}
                to={link.path}
                className={`flex items-center gap-3 px-4 py-3 rounded-xl text-sm font-medium transition-all ${
                  isActive
                    ? "bg-brand-primaryLight text-brand-primary"
                    : "text-brand-textSecondary hover:bg-brand-secSurface hover:text-brand-textPrimary"
                }`}
              >
                {link.icon}
                {link.name}
              </Link>
            );
          })}
        </nav>

        <div className="p-4 border-t border-brand-border">
          <button
            onClick={handleLogout}
            className="flex items-center gap-3 w-full px-4 py-3 rounded-xl text-sm font-medium text-brand-danger hover:bg-red-50 transition-colors"
          >
            <LogOut size={20} />
            Sign Out
          </button>
        </div>
      </aside>

      {/* Main Content Area */}
      <div className="flex-1 flex flex-col min-w-0">
        {/* Navbar */}
        <header className="h-16 bg-white border-b border-brand-border flex items-center justify-between px-6 z-10 shrink-0">
          <div className="flex items-center gap-3 md:hidden">
            <button
              onClick={() => setMobileMenuOpen(true)}
              className="p-1 text-brand-textSecondary hover:text-brand-textPrimary"
            >
              <Menu size={24} />
            </button>
            <span className="font-bold text-base text-brand-textPrimary">AdminPortal</span>
          </div>

          <div className="hidden md:block">
            <span className="text-sm font-medium text-brand-textSecondary">
              System Administrator Mode | Operations Dashboard
            </span>
          </div>

          <div className="flex items-center gap-4">
            <div className="flex items-center gap-2">
              <div className="h-9 w-9 rounded-full bg-blue-100 text-brand-primary font-bold flex items-center justify-center text-sm border border-blue-200">
                {user?.full_name ? user.full_name.charAt(0) : "A"}
              </div>
              <div className="hidden sm:block text-left">
                <p className="text-xs font-semibold text-brand-textPrimary leading-none">{user?.full_name}</p>
                <p className="text-[10px] text-brand-danger font-medium leading-none mt-0.5">Admin</p>
              </div>
            </div>
          </div>
        </header>

        {/* Mobile Sidebar Overlay */}
        {mobileMenuOpen && (
          <div className="fixed inset-0 z-50 md:hidden flex">
            {/* Backdrop */}
            <div
              className="absolute inset-0 bg-slate-900/40 backdrop-blur-sm"
              onClick={() => setMobileMenuOpen(false)}
            />
            {/* Sidebar panel */}
            <div className="relative w-64 bg-white flex flex-col h-full z-10">
              <div className="p-6 border-b border-brand-border flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <ShieldCheck className="text-brand-primary" size={24} />
                  <span className="font-bold text-base text-brand-textPrimary">AdminPortal</span>
                </div>
                <button onClick={() => setMobileMenuOpen(false)}>
                  <X size={20} className="text-brand-textSecondary" />
                </button>
              </div>
              
              <nav className="flex-1 p-4 space-y-1 overflow-y-auto">
                {navLinks.map((link) => {
                  const isActive = location.pathname === link.path;
                  return (
                    <Link
                      key={link.path}
                      to={link.path}
                      onClick={() => setMobileMenuOpen(false)}
                      className={`flex items-center gap-3 px-4 py-3 rounded-xl text-sm font-medium transition-all ${
                        isActive
                          ? "bg-brand-primaryLight text-brand-primary"
                          : "text-brand-textSecondary hover:bg-brand-secSurface hover:text-brand-textPrimary"
                      }`}
                    >
                      {link.icon}
                      {link.name}
                    </Link>
                  );
                })}
              </nav>

              <div className="p-4 border-t border-brand-border">
                <button
                  onClick={handleLogout}
                  className="flex items-center gap-3 w-full px-4 py-3 rounded-xl text-sm font-medium text-brand-danger hover:bg-red-50 transition-colors"
                >
                  <LogOut size={20} />
                  Sign Out
                </button>
              </div>
            </div>
          </div>
        )}

        {/* Scrollable Page Container */}
        <main className="flex-1 overflow-y-auto p-6 md:p-8">
          <div className="max-w-7xl mx-auto w-full">
            <Outlet />
          </div>
        </main>
      </div>
    </div>
  );
};
export default AdminLayout;
