import React, { useState } from "react";
import {
  LayoutDashboard,
  FlaskConical,
  Dna,
  Activity,
  Network,
  Award,
  GitBranch,
  Route,
  Search,
  FileText,
  Menu,
} from "lucide-react";
import DashboardPage from "./pages/DashboardPage";
import CompoundsPage from "./pages/CompoundsPage";
import ProteinsPage from "./pages/ProteinsPage";
import DockingPage from "./pages/DockingPage";
import PpiNetworkPage from "./pages/PpiNetworkPage";
import HubGenesPage from "./pages/HubGenesPage";
import GoAnalysisPage from "./pages/GoAnalysisPage";
import KeggAnalysisPage from "./pages/KeggAnalysisPage";
import SearchPage from "./pages/SearchPage";
import ReportsPage from "./pages/ReportsPage";

const NAV_ITEMS = [
  { id: "dashboard", label: "Dashboard", icon: LayoutDashboard, section: "Overview" },
  { id: "compounds", label: "Compound Explorer", icon: FlaskConical, section: "Reference Catalog" },
  { id: "proteins", label: "Protein Explorer", icon: Dna, section: "Reference Catalog" },
  { id: "docking", label: "Molecular Docking", icon: Activity, section: "Analysis Modules" },
  { id: "ppi", label: "PPI Network (Cytoscape)", icon: Network, section: "Analysis Modules" },
  { id: "hubs", label: "Hub Gene Analysis", icon: Award, section: "Analysis Modules" },
  { id: "go", label: "Gene Ontology (GO)", icon: GitBranch, section: "Analysis Modules" },
  { id: "kegg", label: "KEGG Pathways", icon: Route, section: "Analysis Modules" },
  { id: "search", label: "Global Search", icon: Search, section: "Tools & Exports" },
  { id: "reports", label: "Reports & Datasets", icon: FileText, section: "Tools & Exports" },
];

export default function App() {
  const [activeTab, setActiveTab] = useState("dashboard");
  const [globalQuery, setGlobalQuery] = useState("");
  const [submittedSearch, setSubmittedSearch] = useState("");
  const [mobileOpen, setMobileOpen] = useState(false);

  function handleQuickSearch(e) {
    e.preventDefault();
    if (!globalQuery.trim()) return;
    setSubmittedSearch(globalQuery.trim());
    setActiveTab("search");
  }

  const sections = ["Overview", "Reference Catalog", "Analysis Modules", "Tools & Exports"];

  return (
    <div className="app-shell">
      <aside className={`sidebar ${mobileOpen ? "open" : ""}`}>
        <div className="brand">
          <div className="brand-badge">DN</div>
          <div>
            <h1>DiscDockNet</h1>
            <span>IVDD Docking &amp; Network Biology</span>
          </div>
        </div>

        {sections.map((sec) => (
          <div key={sec}>
            <div className="nav-section-label">{sec}</div>
            {NAV_ITEMS.filter((item) => item.section === sec).map((item) => {
              const Icon = item.icon;
              return (
                <button
                  key={item.id}
                  type="button"
                  className={`nav-btn ${activeTab === item.id ? "active" : ""}`}
                  onClick={() => {
                    setActiveTab(item.id);
                    setMobileOpen(false);
                  }}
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
          <div>AutoDock 4.2.6 &bull; STRING &bull; cytoHubba &bull; GO &amp; KEGG</div>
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
                placeholder="Global search: compound, gene symbol (e.g. MMP13), or PDB ID..."
              />
            </form>
          </div>

          <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
            <span className="badge badge-navy">5 Nutraceuticals</span>
            <span className="badge badge-teal">14 IVDD Targets</span>
          </div>
        </header>

        <main className="content-wrap">
          {activeTab === "dashboard" && <DashboardPage onNavigate={setActiveTab} />}
          {activeTab === "compounds" && <CompoundsPage />}
          {activeTab === "proteins" && <ProteinsPage />}
          {activeTab === "docking" && <DockingPage />}
          {activeTab === "ppi" && <PpiNetworkPage />}
          {activeTab === "hubs" && <HubGenesPage />}
          {activeTab === "go" && <GoAnalysisPage />}
          {activeTab === "kegg" && <KeggAnalysisPage />}
          {activeTab === "search" && <SearchPage initialQuery={submittedSearch} />}
          {activeTab === "reports" && <ReportsPage />}
        </main>
      </div>
    </div>
  );
}
