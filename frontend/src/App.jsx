import React, { useEffect, useState } from "react";
import {
  LayoutDashboard,
  FlaskConical,
  Dna,
  Activity,
  Network,
  Award,
  GitBranch,
  Route,
  Database,
  Search,
  Menu,
  Bot,
} from "lucide-react";
import LandingPage from "./pages/LandingPage";
import DashboardPage from "./pages/DashboardPage";
import CompoundsPage from "./pages/CompoundsPage";
import ProteinsPage from "./pages/ProteinsPage";
import DockingPage from "./pages/DockingPage";
import PpiNetworkPage from "./pages/PpiNetworkPage";
import HubGenesPage from "./pages/HubGenesPage";
import GoAnalysisPage from "./pages/GoAnalysisPage";
import KeggAnalysisPage from "./pages/KeggAnalysisPage";
import DataWorkspacePage from "./pages/DataWorkspacePage";
import SearchPage from "./pages/SearchPage";
import ReportsPage from "./pages/ReportsPage";
import AssistantPage from "./pages/AssistantPage";

const NAV_ITEMS = [
  { id: "dashboard", label: "Research Dashboard", icon: LayoutDashboard, section: "Overview" },
  { id: "assistant", label: "Research Assistant", icon: Bot, section: "Overview" },
  { id: "compounds", label: "Compound Explorer", icon: FlaskConical, section: "Research Modules" },
  { id: "proteins", label: "Protein Targets", icon: Dna, section: "Research Modules" },
  { id: "docking", label: "Molecular Docking", icon: Activity, section: "Research Modules" },
  { id: "ppi", label: "PPI Network", icon: Network, section: "Research Modules" },
  { id: "hubs", label: "Hub Gene Analysis", icon: Award, section: "Research Modules" },
  { id: "go", label: "GO Enrichment", icon: GitBranch, section: "Research Modules" },
  { id: "kegg", label: "KEGG Pathways", icon: Route, section: "Research Modules" },
  { id: "workspace", label: "Data Workspace", icon: Database, section: "Data Management" },
];

const VALID_VIEWS = new Set([
  "landing",
  "dashboard",
  "compounds",
  "proteins",
  "docking",
  "ppi",
  "hubs",
  "go",
  "kegg",
  "workspace",
  "search",
  "reports",
  "assistant",
]);

function readInitialView() {
  const hash = window.location.hash.replace(/^#\/?/, "").trim();
  return VALID_VIEWS.has(hash) ? hash : "landing";
}

export default function App() {
  const [activeTab, setActiveTab] = useState(readInitialView);
  const [globalQuery, setGlobalQuery] = useState("");
  const [submittedSearch, setSubmittedSearch] = useState("");
  const [mobileOpen, setMobileOpen] = useState(false);

  useEffect(() => {
    function onHashChange() {
      const next = readInitialView();
      setActiveTab(next);
    }
    window.addEventListener("hashchange", onHashChange);
    return () => window.removeEventListener("hashchange", onHashChange);
  }, []);

  function navigateTo(tab) {
    const target = VALID_VIEWS.has(tab) ? tab : "dashboard";
    setActiveTab(target);
    setMobileOpen(false);
    if (window.location.hash !== `#/${target}`) {
      window.location.hash = `#/${target}`;
    }
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  function handleQuickSearch(e) {
    e.preventDefault();
    if (!globalQuery.trim()) return;
    setSubmittedSearch(globalQuery.trim());
    navigateTo("workspace");
  }

  if (activeTab === "landing") {
    return (
      <LandingPage
        onStartExploring={() => navigateTo("dashboard")}
        onOpenWorkspace={() => navigateTo("workspace")}
        onNavigateModule={(mod) => navigateTo(mod)}
      />
    );
  }

  const sections = ["Overview", "Research Modules", "Data Management"];

  return (
    <div className="app-shell">
      <aside className={`sidebar ${mobileOpen ? "open" : ""}`}>
        <button
          type="button"
          className="brand brand-btn"
          onClick={() => navigateTo("landing")}
          title="Return to Landing Overview"
        >
          <div className="brand-badge">DN</div>
          <div style={{ textAlign: "left" }}>
            <h1>DiscDockNet</h1>
            <span>IVDD Docking &amp; Network Biology</span>
          </div>
        </button>

        {sections.map((sec) => (
          <div key={sec}>
            <div className="nav-section-label">{sec}</div>
            {NAV_ITEMS.filter((item) => item.section === sec).map((item) => {
              const Icon = item.icon;
              const isActive =
                activeTab === item.id ||
                (item.id === "workspace" && (activeTab === "search" || activeTab === "reports"));
              return (
                <button
                  key={item.id}
                  type="button"
                  className={`nav-btn ${isActive ? "active" : ""}`}
                  onClick={() => navigateTo(item.id)}
                >
                  <Icon size={17} />
                  <span>{item.label}</span>
                </button>
              );
            })}
          </div>
        ))}

        <div className="sidebar-footer">
          <strong>DiscDockNet v1.0</strong>
          <div>AutoDock 4.2.6 &bull; STRING v12 &bull; cytoHubba &bull; GO &amp; KEGG</div>
        </div>
      </aside>

      <div className="main-area">
        <header className="topbar">
          <div style={{ display: "flex", alignItems: "center", gap: 10, flex: 1 }}>
            <button
              type="button"
              className="btn btn-outline mobile-menu-btn"
              onClick={() => setMobileOpen((prev) => !prev)}
            >
              <Menu size={18} />
            </button>

            <form onSubmit={handleQuickSearch} className="topbar-search">
              <Search size={16} color="#64748b" />
              <input
                value={globalQuery}
                onChange={(e) => setGlobalQuery(e.target.value)}
                placeholder="Global search in Data Workspace: compound, gene symbol (e.g. MMP13), or PDB ID..."
              />
            </form>
          </div>

          <div style={{ display: "flex", alignItems: "center", gap: 8, flexWrap: "wrap" }}>
            <span className="badge badge-navy">5 Nutraceuticals</span>
            <span className="badge badge-teal">14 IVDD Targets</span>
          </div>
        </header>

        <main className="content-wrap">
          {activeTab === "dashboard" && <DashboardPage onNavigate={navigateTo} />}
          {activeTab === "compounds" && (
            <CompoundsPage
              onBackDashboard={() => navigateTo("dashboard")}
              onOpenWorkspace={() => navigateTo("workspace")}
            />
          )}
          {activeTab === "proteins" && (
            <ProteinsPage
              onBackDashboard={() => navigateTo("dashboard")}
              onOpenWorkspace={() => navigateTo("workspace")}
            />
          )}
          {activeTab === "docking" && (
            <DockingPage
              onBackDashboard={() => navigateTo("dashboard")}
              onOpenWorkspace={() => navigateTo("workspace")}
            />
          )}
          {activeTab === "ppi" && (
            <PpiNetworkPage
              onBackDashboard={() => navigateTo("dashboard")}
              onOpenWorkspace={() => navigateTo("workspace")}
            />
          )}
          {activeTab === "hubs" && (
            <HubGenesPage
              onBackDashboard={() => navigateTo("dashboard")}
              onOpenWorkspace={() => navigateTo("workspace")}
            />
          )}
          {activeTab === "go" && (
            <GoAnalysisPage
              onBackDashboard={() => navigateTo("dashboard")}
              onOpenWorkspace={() => navigateTo("workspace")}
            />
          )}
          {activeTab === "kegg" && (
            <KeggAnalysisPage
              onBackDashboard={() => navigateTo("dashboard")}
              onOpenWorkspace={() => navigateTo("workspace")}
            />
          )}
          {activeTab === "workspace" && (
            <DataWorkspacePage
              initialSearch={submittedSearch}
              onBackDashboard={() => navigateTo("dashboard")}
            />
          )}
          {activeTab === "search" && <SearchPage initialQuery={submittedSearch} />}
          {activeTab === "reports" && <ReportsPage />}
          {activeTab === "assistant" && (
            <AssistantPage
              onBackDashboard={() => navigateTo("dashboard")}
              onOpenWorkspace={() => navigateTo("workspace")}
            />
          )}
        </main>
      </div>
    </div>
  );
}
