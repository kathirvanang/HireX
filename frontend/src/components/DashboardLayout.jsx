import { NavLink, Outlet } from "react-router-dom";
import {
  LayoutDashboard,
  FileText,
  Target,
  BriefcaseBusiness,
  ChartNoAxesColumn,
  GraduationCap,
  History,
  ClipboardList,
  TrendingUp,
  Sparkles,
  ChevronRight,
} from "lucide-react";

import "./DashboardLayout.css";

const menuItems = [
  { path: "/dashboard", icon: LayoutDashboard, label: "Dashboard" },
  { path: "/resume", icon: FileText, label: "Resume" },
  { path: "/job_matcher", icon: Target, label: "Job Matcher" },
  {
    path: "/recommended_jobs",
    icon: BriefcaseBusiness,
    label: "Recommended Jobs",
  },
  { path: "/skill_gap", icon: ChartNoAxesColumn, label: "Skill Gap" },
  {
    path: "/learning_roadmap",
    icon: GraduationCap,
    label: "Learning Roadmap",
  },
  { path: "/history", icon: History, label: "History" },
  {
    path: "/job_match_history",
    icon: ClipboardList,
    label: "Match History",
  },
  {
    path: "/job_match_analytics",
    icon: TrendingUp,
    label: "Match Analytics",
  },
];

function DashboardLayout() {
  return (
    <div className="dashboard-layout">
      <aside className="dashboard-sidebar">
        {/* SIDEBAR SECTION HEADING */}
        <div className="sidebar-section-heading">
          <span className="sidebar-label">WORKSPACE</span>
          <span className="sidebar-section-line"></span>
        </div>

        {/* NAVIGATION MENU */}
        <nav className="dashboard-menu">
          {menuItems.map((item) => {
            const Icon = item.icon;

            return (
              <NavLink
                key={item.path}
                to={item.path}
                end={item.path === "/dashboard"}
                className={({ isActive }) =>
                  `dashboard-menu-link ${isActive ? "active" : ""}`
                }
              >
                <span className="dashboard-menu-icon">
                  <Icon size={19} strokeWidth={1.9} />
                </span>

                <span className="dashboard-menu-text">
                  {item.label}
                </span>

                <ChevronRight
                  className="sidebar-chevron"
                  size={15}
                  strokeWidth={2}
                />
              </NavLink>
            );
          })}
        </nav>

        {/* SIDEBAR FOOTER */}
        <div className="sidebar-footer">
          <div className="sidebar-footer-icon">
            <Sparkles size={19} />
          </div>

          <div className="sidebar-footer-content">
            <strong>HireX Career</strong>
            <p>Your next step starts here</p>
          </div>
        </div>
      </aside>

      {/* MAIN CONTENT */}
      <main className="dashboard-main">
        <div className="dashboard-page-content">
          <Outlet />
        </div>
      </main>
    </div>
  );
}

export default DashboardLayout;