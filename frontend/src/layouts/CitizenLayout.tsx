import React from "react";
import { Link, Outlet, useLocation, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { updateUserLanguage } from "../api/auth";
import {
  LayoutDashboard,
  MessageSquare,
  ClipboardList,
  Bell,
  User,
  LogOut,
  ShieldCheck,
  Menu,
  X
} from "lucide-react";

export const CitizenLayout: React.FC = () => {
  const { user, logoutUser, syncProfile } = useAuth();
  const location = useLocation();
  const navigate = useNavigate();
  const [mobileMenuOpen, setMobileMenuOpen] = React.useState(false);

  const navLinks = [
    { name: "Dashboard", path: "/citizen", icon: <LayoutDashboard size={20} /> },
    { name: "AI Chat Assistant", path: "/citizen/chat", icon: <MessageSquare size={20} /> },
    { name: "My Complaints", path: "/citizen/complaints", icon: <ClipboardList size={20} /> },
    { name: "Notifications", path: "/citizen/notifications", icon: <Bell size={20} /> },
    { name: "My Profile", path: "/citizen/profile", icon: <User size={20} /> },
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
          <span className="font-bold text-lg text-brand-textPrimary tracking-tight">CitizenPortal</span>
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
            <span className="font-bold text-base text-brand-textPrimary">CitizenPortal</span>
          </div>

          <div className="hidden md:block">
            <span className="text-sm font-medium text-brand-textSecondary">
              Welcome back, <strong className="text-brand-textPrimary font-semibold">{user?.full_name}</strong>
            </span>
          </div>

          <div className="flex items-center gap-4">
            {/* Language Selector */}
            <div className="flex items-center">
              <select
                value={user?.preferred_language || "en"}
                onChange={async (e) => {
                  try {
                    await updateUserLanguage(e.target.value);
                    await syncProfile();
                  } catch (err) {
                    console.error("Failed to update language:", err);
                  }
                }}
                className="bg-brand-secSurface text-brand-textPrimary text-xs font-semibold rounded-lg px-2.5 py-1.5 border border-brand-border outline-none focus:border-brand-primary cursor-pointer transition-all"
              >
                <option value="en">English</option>
                <option value="ta">தமிழ் (Tamil)</option>
                <option value="hi">हिन्दी (Hindi)</option>
                <option value="te">తెలుగు (Telugu)</option>
                <option value="kn">ಕನ್ನಡ (Kannada)</option>
                <option value="ml">മലയാളം (Malayalam)</option>
              </select>
            </div>

            <Link to="/citizen/notifications" className="relative p-2 text-brand-textSecondary hover:text-brand-textPrimary rounded-lg hover:bg-brand-secSurface transition-colors">
              <Bell size={20} />
            </Link>
            
            <div className="h-8 w-px bg-brand-border" />

            <div className="flex items-center gap-2">
              <div className="h-9 w-9 rounded-full bg-brand-primaryLight text-brand-primary font-bold flex items-center justify-center text-sm border border-blue-200">
                {user?.full_name ? user.full_name.charAt(0) : "C"}
              </div>
              <div className="hidden sm:block text-left">
                <p className="text-xs font-semibold text-brand-textPrimary leading-none">{user?.full_name}</p>
                <p className="text-[10px] text-brand-textMuted leading-none mt-0.5">Citizen</p>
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
                  <span className="font-bold text-base text-brand-textPrimary">CitizenPortal</span>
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

      {/* Bottom Nav on Mobile for core pages */}
      <div className="md:hidden h-16 bg-white border-t border-brand-border flex items-center justify-around z-20 shrink-0">
        {navLinks.slice(0, 3).map((link) => {
          const isActive = location.pathname === link.path;
          return (
            <Link
              key={link.path}
              to={link.path}
              className={`flex flex-col items-center justify-center w-12 h-12 rounded-lg ${
                isActive ? "text-brand-primary" : "text-brand-textMuted"
              }`}
            >
              {link.icon}
              <span className="text-[9px] font-medium mt-1 leading-none">{link.name.split(" ")[0]}</span>
            </Link>
          );
        })}
        <Link
          to="/citizen/profile"
          className={`flex flex-col items-center justify-center w-12 h-12 rounded-lg ${
            location.pathname === "/citizen/profile" ? "text-brand-primary" : "text-brand-textMuted"
          }`}
        >
          <User size={20} />
          <span className="text-[9px] font-medium mt-1 leading-none">Profile</span>
        </Link>
      </div>
    </div>
  );
};
export default CitizenLayout;
