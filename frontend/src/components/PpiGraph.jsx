import React, { useEffect, useRef } from "react";
import cytoscape from "cytoscape";
import { ZoomIn, ZoomOut, Maximize2, RotateCcw } from "lucide-react";

export default function PpiGraph({ nodes, edges, onSelectNode }) {
  const containerRef = useRef(null);
  const cyRef = useRef(null);

  useEffect(() => {
    if (!containerRef.current) return;

    const elements = [
      ...nodes.map((n) => ({
        data: {
          id: n.id,
          label: n.label,
          protein_name: n.protein_name || n.label,
          pdb_id: n.pdb_id || "N/A",
          functional_category: n.functional_category || "Imported Node",
          degree: n.degree || 0,
          is_hub: n.is_hub,
          hub_rank: n.hub_rank,
        },
      })),
      ...edges.map((e) => ({
        data: {
          id: e.id,
          source: e.source,
          target: e.target,
          combined_score: e.combined_score,
          experimental_score: e.experimental_score ?? 0,
          database_score: e.database_score ?? 0,
          textmining_score: e.textmining_score ?? 0,
          coexpression_score: e.coexpression_score ?? 0,
          interaction_source: e.interaction_source,
        },
      })),
    ];

    const cy = cytoscape({
      container: containerRef.current,
      elements,
      style: [
        {
          selector: "node",
          style: {
            "background-color": (ele) => (ele.data("is_hub") ? "#0d9488" : "#0f2942"),
            label: "data(label)",
            color: "#ffffff",
            "text-valign": "center",
            "text-halign": "center",
            "font-size": 11,
            "font-weight": 700,
            width: (ele) => Math.min(62, 34 + (ele.data("degree") || 0) * 3),
            height: (ele) => Math.min(62, 34 + (ele.data("degree") || 0) * 3),
            "border-width": 2,
            "border-color": (ele) => (ele.data("is_hub") ? "#99f6e4" : "#93c5fd"),
          },
        },
        {
          selector: "node:selected",
          style: {
            "border-width": 4,
            "border-color": "#f59e0b",
            "background-color": "#1e40af",
          },
        },
        {
          selector: "edge",
          style: {
            width: (ele) => {
              const s = ele.data("combined_score");
              return s ? Math.max(1.5, s * 4) : 2;
            },
            "line-color": (ele) => ((ele.data("experimental_score") || 0) > 0 ? "#0d9488" : "#94a3b8"),
            "line-style": (ele) => ((ele.data("experimental_score") || 0) > 0 ? "solid" : "dashed"),
            "curve-style": "bezier",
            opacity: (ele) => ((ele.data("experimental_score") || 0) > 0 ? 0.85 : 0.6),
          },
        },
        {
          selector: "edge.highlighted",
          style: {
            "line-color": "#0d9488",
            width: 3.5,
            opacity: 1,
          },
        },
      ],
      layout: {
        name: nodes.length > 1 ? "cose" : "circle",
        animate: false,
        padding: 36,
      },
    });

    cy.on("tap", "node", (evt) => {
      const node = evt.target;
      cy.edges().removeClass("highlighted");
      node.connectedEdges().addClass("highlighted");
      const neighbors = node.neighborhood("node").map((n) => n.data());
      if (onSelectNode) {
        onSelectNode({
          ...node.data(),
          neighbors,
        });
      }
    });

    cy.on("tap", (evt) => {
      if (evt.target === cy) {
        cy.edges().removeClass("highlighted");
        if (onSelectNode) onSelectNode(null);
      }
    });

    cyRef.current = cy;
    return () => {
      cy.destroy();
      cyRef.current = null;
    };
  }, [nodes, edges, onSelectNode]);

  function zoomBy(factor) {
    if (!cyRef.current) return;
    cyRef.current.zoom({
      level: cyRef.current.zoom() * factor,
      renderedPosition: {
        x: containerRef.current.clientWidth / 2,
        y: containerRef.current.clientHeight / 2,
      },
    });
  }

  function resetLayout() {
    if (!cyRef.current) return;
    cyRef.current.layout({ name: nodes.length > 1 ? "cose" : "circle", animate: true, padding: 36 }).run();
  }

  return (
    <div>
      <div className="toolbar" style={{ marginBottom: 10 }}>
        <button type="button" className="btn btn-outline" onClick={() => zoomBy(1.25)}>
          <ZoomIn size={14} /> Zoom In
        </button>
        <button type="button" className="btn btn-outline" onClick={() => zoomBy(0.8)}>
          <ZoomOut size={14} /> Zoom Out
        </button>
        <button type="button" className="btn btn-outline" onClick={() => cyRef.current?.fit(undefined, 32)}>
          <Maximize2 size={14} /> Fit View
        </button>
        <button type="button" className="btn btn-outline" onClick={resetLayout}>
          <RotateCcw size={14} /> Re-layout
        </button>
        <span className="badge badge-navy">Regular Protein Node</span>
        <span className="badge badge-teal">Top 5 Hub Gene</span>
        <span className="badge badge-green">Solid: Experimental (escore &gt; 0)</span>
        <span className="badge badge-amber">Dashed: Predicted / Text-mining Only</span>
      </div>
      <div ref={containerRef} className="cy-container" />
    </div>
  );
}
