import React, { useEffect, useState } from "react";
import { Link, NavLink, useNavigate } from "react-router-dom";
import {
  BarChart3,
  Bell,
  Building2,
  CheckSquare,
  ClipboardList,
  FilePlus2,
  History,
  Landmark,
  LayoutDashboard,
  LogOut,
  MapPin,
  Menu,
  Scale,
  ShieldCheck,
  Sliders,
  UserCircle,
  Users,
  X,
} from "lucide-react";
import { useAuth } from "../contexts/AuthContext";
import { ROLES, ROLE_LABELS } from "../constants/roles";
import { notificationService } from "../services/notificationService";

const NAV_ITEMS = [
  { to: "/dashboard", label: "Dashboard", icon: LayoutDashboard, roles: null },
  {
    to: "/complaints/new",
    label: "Submit Grievance",
    icon: FilePlus2,
    roles: [ROLES.CITIZEN],
  },
  { to: "/complaints", label: "Complaints", icon: ClipboardList, roles: null },
  {
    to: "/field-operations",
    label: "Field Tasks",
    icon: CheckSquare,
    roles: [ROLES.FIELD_OFFICER, ROLES.SUPER_ADMIN],
  },
  {
    to: "/resolutions",
    label: "Resolution Approvals",
    icon: ShieldCheck,
    roles: [ROLES.DEPARTMENT_ADMIN, ROLES.MUNICIPAL_ADMIN, ROLES.SUPER_ADMIN],
  },
  {
    to: "/reviews",
    label: "Grievance Reviews",
    icon: Scale,
    roles: [ROLES.GRIEVANCE_REVIEWER, ROLES.SUPER_ADMIN],
  },
  { to: "/map", label: "Map View", icon: MapPin, roles: null },
  {
    to: "/analytics",
    label: "Analytics & Reports",
    icon: BarChart3,
    roles: [ROLES.DEPARTMENT_ADMIN, ROLES.MUNICIPAL_ADMIN, ROLES.SUPER_ADMIN],
  },
  {
    to: "/departments",
    label: "Departments",
    icon: Building2,
    roles: [ROLES.MUNICIPAL_ADMIN, ROLES.SUPER_ADMIN],
  },
  {
    to: "/locations",
    label: "Municipalities & Wards",
    icon: Landmark,
    roles: [ROLES.SUPER_ADMIN],
  },
  {
    to: "/users",
    label: "User Management",
    icon: Users,
    roles: [ROLES.MUNICIPAL_ADMIN, ROLES.SUPER_ADMIN],
  },
  {
    to: "/sla",
    label: "SLA & Escalations",
    icon: Sliders,
    roles: [ROLES.DEPARTMENT_ADMIN, ROLES.MUNICIPAL_ADMIN, ROLES.SUPER_ADMIN],
  },
  {
    to: "/audit-logs",
    label: "Audit Logs",
    icon: History,
    roles: [ROLES.SUPER_ADMIN],
  },
  { to: "/notifications", label: "Notifications", icon: Bell, roles: null },
  { to: "/profile", label: "Profile & Security", icon: UserCircle, roles: null },
];

export function DashboardLayout({ children }) {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [unreadCount, setUnreadCount] = useState(0);

  useEffect(() => {
    let active = true;
    notificationService
      .unreadCount()
      .then((res) => {
        if (active) setUnreadCount(res.unread_count || 0);
      })
      .catch(() => {});
    return () => {
      active = false;
    };
  }, []);

  const visibleItems = NAV_ITEMS.filter(
    (item) => !item.roles || (user && item.roles.includes(user.role_code))
  );

  const handleLogout = async () => {
    await logout();
    navigate("/login");
  };

  return (
    <div className="flex min-h-screen bg-slate-50">
      {/* Mobile overlay */}
      {sidebarOpen && (
        <div
          className="fixed inset-0 z-30 bg-slate-900/40 lg:hidden"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      {/* Fixed Sidebar */}
      <aside
        className={`fixed inset-y-0 left-0 z-40 flex w-64 flex-col border-r border-slate-200 bg-civic-navy text-slate-100 transition-transform lg:translate-x-0 ${
          sidebarOpen ? "translate-x-0" : "-translate-x-full"
        }`}
      >
        <div className="flex h-16 items-center justify-between border-b border-civic-navy-light px-5">
          <Link to="/dashboard" className="flex items-center gap-2.5">
            <Landmark className="h-6 w-6 text-emerald-300" />
            <div>
              <span className="block text-base font-bold tracking-tight text-white">
                CivicConnect
              </span>
              <span className="block text-[10px] uppercase tracking-wider text-slate-300">
                Grievance Portal
              </span>
            </div>
          </Link>
          <button
            type="button"
            onClick={() => setSidebarOpen(false)}
            className="rounded p-1 text-slate-300 hover:bg-civic-navy-light lg:hidden"
            aria-label="Close navigation"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        <nav className="flex-1 space-y-1 overflow-y-auto px-3 py-4" aria-label="Sidebar Navigation">
          {visibleItems.map((item) => {
            const Icon = item.icon;
            return (
              <NavLink
                key={item.to}
                to={item.to}
                onClick={() => setSidebarOpen(false)}
                className={({ isActive }) =>
                  `flex items-center justify-between rounded-md px-3 py-2 text-sm font-medium transition-colors ${
                    isActive
                      ? "bg-civic-navy-light text-white"
                      : "text-slate-200 hover:bg-civic-navy-dark hover:text-white"
                  }`
                }
              >
                <span className="flex items-center gap-2.5">
                  <Icon className="h-4 w-4 shrink-0" />
                  <span>{item.label}</span>
                </span>
                {item.to === "/notifications" && unreadCount > 0 && (
                  <span className="rounded-full bg-emerald-500 px-2 py-0.5 text-[10px] font-bold text-white">
                    {unreadCount}
                  </span>
                )}
              </NavLink>
            );
          })}
        </nav>

        <div className="border-t border-civic-navy-light p-4">
          <div className="mb-3">
            <p className="truncate text-sm font-semibold text-white">{user?.full_name}</p>
            <p className="truncate text-xs text-slate-300">
              {ROLE_LABELS[user?.role_code] || user?.role_code}
            </p>
          </div>
          <button
            type="button"
            onClick={handleLogout}
            className="flex w-full items-center justify-center gap-2 rounded-md border border-slate-500/50 px-3 py-1.5 text-xs font-medium text-slate-100 hover:bg-civic-navy-dark"
          >
            <LogOut className="h-3.5 w-3.5" />
            Sign Out
          </button>
        </div>
      </aside>

      {/* Main Content */}
      <div className="flex flex-1 flex-col lg:pl-64">
        <header className="sticky top-0 z-20 flex h-16 items-center justify-between border-b border-slate-200 bg-white px-4 sm:px-6">
          <div className="flex items-center gap-3">
            <button
              type="button"
              onClick={() => setSidebarOpen(true)}
              className="rounded-md p-1.5 text-slate-600 hover:bg-slate-100 lg:hidden"
              aria-label="Open navigation"
            >
              <Menu className="h-5 w-5" />
            </button>
            <span className="text-sm font-medium text-slate-700">
              {user?.municipality_name || "CivicConnect Municipal Administration"}
            </span>
          </div>

          <div className="flex items-center gap-4">
            <Link
              to="/notifications"
              className="relative rounded-full p-2 text-slate-600 hover:bg-slate-100"
              aria-label="Notifications"
            >
              <Bell className="h-5 w-5" />
              {unreadCount > 0 && (
                <span className="absolute right-1 top-1 flex h-4 min-w-[16px] items-center justify-center rounded-full bg-civic-crimson px-1 text-[10px] font-bold text-white">
                  {unreadCount}
                </span>
              )}
            </Link>
            <Link
              to="/profile"
              className="hidden items-center gap-2 rounded-md border border-slate-200 px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50 sm:flex"
            >
              <UserCircle className="h-4 w-4 text-civic-navy" />
              <span>{user?.full_name}</span>
            </Link>
          </div>
        </header>

        <main className="flex-1 p-4 sm:p-6">{children}</main>
      </div>
    </div>
  );
}
