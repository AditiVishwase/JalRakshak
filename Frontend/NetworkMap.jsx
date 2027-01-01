import { useEffect, useMemo, useRef, useState } from "react";
import { LocateFixed, Minus, Plus, RotateCcw } from "lucide-react";

const STATUS_COLOR = {
  normal: "#a8d957",
  warning: "#f1b84b",
  abnormal: "#ff8b45",
  leak: "#fb6371",
  unavailable: "#637483",
};

export default function NetworkMap({ network, leaks = [], selectedPipe, selectedNode, statusFilter = "all", onSelectPipe, onSelectNode, compact = false }) {
  const [zoom, setZoom] = useState(1);
  const [pan, setPan] = useState({ x: 0, y: 0 });
  const [dragging, setDragging] = useState(false);
  const dragStart = useRef(null);
  const svgRef = useRef(null);
  const activePipe = selectedPipe;
  const scoreByPipe = useMemo(() => new Map(leaks.map((item) => [item.pipe_id, item.score])), [leaks]);
  const nodeById = useMemo(() => new Map((network?.nodes || []).map((node) => [node.id, node])), [network]);
  const pipes = network?.pipes || [];
  const nodes = network?.nodes || [];

  const changeZoom = (delta) => setZoom((current) => Math.max(0.65, Math.min(1.8, current + delta)));
  const reset = () => { setZoom(1); setPan({ x: 0, y: 0 }); };
  useEffect(() => {
    const svg = svgRef.current;
    if (!svg) return undefined;
    const handleWheel = (event) => {
      event.preventDefault();
      setZoom((current) => Math.max(0.65, Math.min(1.8, current + (event.deltaY < 0 ? 0.06 : -0.06))));
    };
    svg.addEventListener("wheel", handleWheel, { passive: false });
    return () => svg.removeEventListener("wheel", handleWheel);
  }, []);
  const onPointerDown = (event) => {
    if (event.target.closest("[data-pipe]") || event.target.closest("[data-node]")) return;
    setDragging(true);
    dragStart.current = { x: event.clientX - pan.x, y: event.clientY - pan.y };
    event.currentTarget.setPointerCapture(event.pointerId);
  };
  const onPointerMove = (event) => {
    if (dragging && dragStart.current) setPan({ x: event.clientX - dragStart.current.x, y: event.clientY - dragStart.current.y });
  };

  return (
    <div className={`network-wrap ${compact ? "network-compact" : ""}`}>
      <svg
        ref={svgRef}
        className={`network-svg ${dragging ? "dragging" : ""}`}
        viewBox="0 0 790 510"
        role="img"
        aria-label="Interactive hydraulic distribution network map"
        onPointerDown={onPointerDown}
        onPointerMove={onPointerMove}
        onPointerUp={() => { setDragging(false); dragStart.current = null; }}
        onPointerCancel={() => { setDragging(false); dragStart.current = null; }}
      >
        <defs>
          <pattern id="map-grid" width="32" height="32" patternUnits="userSpaceOnUse">
            <path d="M 32 0 L 0 0 0 32" fill="none" stroke="#203541" strokeOpacity=".27" strokeWidth="1" />
          </pattern>
          <marker id="flow-arrow" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">
            <path d="M 0 0 L 10 5 L 0 10 z" fill="#6d8991" />
          </marker>
        </defs>
        <rect width="790" height="510" fill="url(#map-grid)" />
        <g transform={`translate(${pan.x} ${pan.y}) translate(395 255) scale(${zoom}) translate(-395 -255)`}>
          {pipes.map((pipe) => {
            const start = nodeById.get(pipe.from);
            const end = nodeById.get(pipe.to);
            if (!start || !end) return null;
            const isSelected = activePipe === pipe.id;
            const isFiltered = statusFilter === "all" || pipe.status === statusFilter;
            const score = scoreByPipe.get(pipe.id);
            const color = score >= 50 ? STATUS_COLOR.leak : STATUS_COLOR[pipe.status] || STATUS_COLOR.normal;
            const reverseFlow = pipe.flow_lps != null && pipe.flow_lps < 0;
            const origin = reverseFlow ? end : start;
            const destination = reverseFlow ? start : end;
            const mx = start.x + (end.x - start.x) * 0.57;
            const my = start.y + (end.y - start.y) * 0.57;
            return (
              <g
                key={pipe.id}
                data-pipe={pipe.id}
                className="pipe-hit"
                onClick={(event) => { event.stopPropagation(); onSelectPipe?.(pipe.id); }}
                onKeyDown={(event) => { if (event.key === "Enter" || event.key === " ") onSelectPipe?.(pipe.id); }}
                role="button"
                tabIndex={0}
                aria-label={`${pipe.id}, ${pipe.status}, ${Math.abs(pipe.flow_lps ?? 0)} litres per second, ${reverseFlow ? "reverse" : "forward"} flow`}
              >
                <line x1={start.x} y1={start.y} x2={end.x} y2={end.y} className="pipe-halo" stroke={isSelected ? color : "transparent"} opacity={isFiltered ? 1 : 0.15} />
                <line x1={origin.x} y1={origin.y} x2={destination.x} y2={destination.y} className="pipe-line" stroke={color} strokeWidth={isSelected ? 5 : 3} markerEnd="url(#flow-arrow)" opacity={isFiltered ? 1 : 0.15} />
                <line x1={start.x} y1={start.y} x2={end.x} y2={end.y} className="pipe-interaction" opacity={isFiltered ? 1 : 0.15} />
                <rect x={mx - 24} y={my - 14} width="48" height="19" rx="6" fill="#101f29" stroke={isSelected ? color : "#253a45"} opacity={isFiltered ? 1 : 0.2} />
                <text x={mx} y={my - 1} className="pipe-label" textAnchor="middle" opacity={isFiltered ? 1 : 0.2}>{pipe.id}</text>
              </g>
            );
          })}
          {nodes.map((node) => {
            const nodeColor = node.type === "reservoir" ? "#4cc9c0" : node.status === "warning" ? STATUS_COLOR.warning : "#91b9c0";
            const isSelected = selectedNode === node.id;
            return (
              <g key={node.id} data-node={node.id} className={`map-node ${isSelected ? "node-selected" : ""}`} role={onSelectNode ? "button" : "img"} tabIndex={onSelectNode ? 0 : undefined} aria-label={`${node.id}, ${node.type}${onSelectNode ? ", select node" : ""}`} onClick={onSelectNode ? (event) => { event.stopPropagation(); onSelectNode(node.id); } : undefined} onKeyDown={onSelectNode ? (event) => { if (event.key === "Enter" || event.key === " ") onSelectNode(node.id); } : undefined}>
                {node.type === "reservoir" ? <path d={`M ${node.x - 11} ${node.y - 8} L ${node.x + 11} ${node.y - 8} L ${node.x + 11} ${node.y + 8} Q ${node.x} ${node.y + 14} ${node.x - 11} ${node.y + 8} Z`} fill="#143e46" stroke={nodeColor} strokeWidth={isSelected ? 3 : 2} /> :
                  node.type === "tank" ? <path d={`M ${node.x - 11} ${node.y - 12} L ${node.x + 11} ${node.y - 12} L ${node.x + 9} ${node.y + 10} L ${node.x - 9} ${node.y + 10} Z`} fill="#143e46" stroke={nodeColor} strokeWidth={isSelected ? 3 : 2} /> :
                    <circle cx={node.x} cy={node.y} r={isSelected ? 10 : 8} fill="#122a32" stroke={nodeColor} strokeWidth={isSelected ? 3 : 2} />}
                <text x={node.x} y={node.y - 17} className="node-label" textAnchor="middle">{node.id}</text>
                {!compact && <text x={node.x} y={node.y + 27} className="node-pressure" textAnchor="middle">{node.pressure_m} m</text>}
              </g>
            );
          })}
        </g>
      </svg>
      <div className="map-controls" aria-label="Map controls">
        <button className="icon-button" onClick={() => changeZoom(0.12)} title="Zoom in" aria-label="Zoom in"><Plus size={15} /></button>
        <button className="icon-button" onClick={() => changeZoom(-0.12)} title="Zoom out" aria-label="Zoom out"><Minus size={15} /></button>
        <button className="icon-button" onClick={reset} title="Reset view" aria-label="Reset view"><RotateCcw size={14} /></button>
      </div>
      <div className="map-legend">
        <span><i className="legend-dot normal" />Normal</span><span><i className="legend-dot warning" />Warning</span>
        <span><i className="legend-dot abnormal" />Abnormal</span><span><i className="legend-dot leak" />Suspected leak</span>
        <span><i className="legend-dot unavailable" />Unavailable</span>
      </div>
      <div className="map-hint"><LocateFixed size={12} /> Select a pipe or node · Drag to pan · Scroll to zoom</div>
    </div>
  );
}
