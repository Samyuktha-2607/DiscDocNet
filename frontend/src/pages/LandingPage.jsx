import React from "react";
import { ArrowRight } from "lucide-react";

export default function LandingPage({ onStartExploring }) {
  return (
    <div className="landing-shell">
      <header className="landing-nav">
        <div className="landing-brand">
          <div className="landing-logo-mark" aria-hidden="true">
            <svg width="36" height="36" viewBox="0 0 36 36" fill="none">
              <rect width="36" height="36" rx="9" fill="#0F2942" />
              <circle cx="11" cy="12" r="3" fill="#2DD4BF" />
              <circle cx="25" cy="11" r="2.8" fill="#93C5FD" />
              <circle cx="18" cy="24" r="3.4" fill="#2DD4BF" />
              <path d="M11 12L25 11L18 24Z" stroke="#5EEAD4" strokeWidth="1.6" strokeOpacity="0.85" />
            </svg>
          </div>
          <div>
            <span className="landing-wordmark">DiscDockNet</span>
            <span className="landing-submark">Structural &amp; Network Pharmacology</span>
          </div>
        </div>
      </header>

      <main className="landing-main landing-main-centered">
        <section className="hero-section hero-section-minimal">
          <div className="hero-badge-row">
            <span className="badge badge-teal">Intervertebral Disc Degeneration</span>
          </div>

          <h1 className="hero-title hero-title-minimal">
            Integrated Molecular Docking and Network Analysis of Nutraceuticals in IVDD
          </h1>

          <p className="hero-lead hero-lead-minimal">
            DiscDockNet brings together ligand&ndash;receptor molecular docking, protein&ndash;protein interaction topology, and pathway enrichment for five natural nutraceuticals targeting human intervertebral disc degeneration. Enter the research workspace to inspect verified binding structures, hub genes, and biological enrichment results.
          </p>

          <div className="hero-cta-minimal">
            <button type="button" className="btn btn-hero btn-hero-prominent" onClick={onStartExploring}>
              Start Exploring <ArrowRight size={18} />
            </button>
          </div>
        </section>
      </main>

      <footer className="landing-footer">
        <div>
          <strong>DiscDockNet</strong> &bull; Integrated Molecular Docking &amp; Network Biology Platform for IVDD
        </div>
        <div>
          Verified Computational Research Workspace
        </div>
      </footer>
    </div>
  );
}
