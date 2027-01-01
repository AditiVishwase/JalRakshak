import { useCallback, useEffect, useState } from "react";
import {
  Activity, AlertOctagon, AlertTriangle, ArrowDownRight, Bell, Check,
  CheckCircle2, ChevronDown, ChevronRight, CircleDot, Clock3, Download, Droplets,
  FileText, Filter, Gauge, GitBranch, HardDrive, LayoutDashboard, LoaderCircle,
  Menu, Network, Radio, RefreshCw, Search, Server, ShieldCheck, SlidersHorizontal,
  Sparkles, Upload, Waves, X,
} from "lucide-react";
import {
  CartesianGrid, Legend, Line, LineChart, ResponsiveContainer,
  Tooltip, XAxis, YAxis,
} from "recharts";
import NetworkMap from "./NetworkMap.jsx";
import { API_ROOT, get, request, scenarioPath } from "./api.js";

const NAV_ITEMS = [
  { id: "overview", label: "Overview", icon: LayoutDashboard },
  { id: "network", label: "Network Monitor", icon: Network },
  { id: "diagnosis", label: "Cause Diagnosis", icon: Sparkles },
  { id: "leaks", label: "Leak Localization", icon: LocateIcon },
  { id: "analytics", label: "Analytics", icon: Activity },
  { id: "sensors", label: "Sensor Monitoring", icon: Radio },
  { id: "alerts", label: "Alerts & Notifications", icon: Bell },
  { id: "datasets", label: "Dataset Management", icon: HardDrive },
];

function LocateIcon(props) { return <GitBranch {...props} />; }

const CHART_COLORS = { lime: "#a8d957", cyan: "#4cc9c0", amber: "#f1b84b", red: "#fb6371", muted: "#718993" };
const SCENARIO_LABELS = {
  normal_supply: "Normal Water Supply", tank_filling: "Tank Filling",
  abnormal_pressure: "Abnormal Pressure", abnormal_flow: "Abnormal Flow",
  simulated_leakage: "Simulated Pipeline Leakage", sensor_fault: "Sensor Malfunction",
  communication_failure: "Sensor Communication Failure", abnormal_demand: "Abnormal Water Demand",
};

function statusColor(status) {
  return ({ critical: "red", leak: "red", warning: "amber", abnormal: "orange", info: "cyan", normal: "green", Stable: "green", Attention: "amber", online: "green", offline: "muted" })[status] || "muted";
}

function formatTime(value) {
  if (!value) return "—";
  return new Date(value).toLocaleString(undefined, { month: "short", day: "numeric", hour: "2-digit", minute: "2-digit" });
}

function Tag({ children, tone = "muted", dot = false }) {
  return <span className={`tag tag-${tone}`}>{dot && <i className="tag-dot" />}{children}</span>;
}

function SectionTitle({ eyebrow, title, subtitle, action }) {
  return <div className="section-title"><div><div className="eyebrow">{eyebrow}</div><h1>{title}</h1>{subtitle && <p>{subtitle}</p>}</div>{action}</div>;
}

function Panel({ title, subtitle, action, children, className = "" }) {
  return <section className={`panel ${className}`}><div className="panel-heading"><div><h2>{title}</h2>{subtitle && <p>{subtitle}</p>}</div>{action}</div>{children}</section>;
}

function EmptyState({ icon: Icon = Activity, title, text }) {
  return <div className="empty-state"><Icon size={24} /><strong>{title}</strong><span>{text}</span></div>;
}

function LoadingState() {
  return <div className="loading-state"><LoaderCircle className="spin" size={20} />Loading network data…</div>;
}

function MetricCard({ icon: Icon, label, value, unit, note, tone = "green", trend }) {
  return <div className={`metric-card metric-${tone}`}><div className="metric-top"><span className="metric-icon"><Icon size={17} /></span><span className="metric-label">{label}</span>{trend && <span className="metric-trend">{trend}</span>}</div><div className="metric-value">{value}<small>{unit}</small></div><div className="metric-note">{note}</div></div>;
}

function ChartTooltip({ active, payload, label }) {
  if (!active || !payload?.length) return null;
  return <div className="chart-tooltip"><b>{label}</b>{payload.map((entry) => <div key={entry.dataKey}><i style={{ background: entry.color }} />{entry.name}: <strong>{entry.value}</strong> {entry.unit || ""}</div>)}</div>;
}

export default function App() {
  const [page, setPage] = useState("overview");
  const [scenario, setScenario] = useState(() => localStorage.getItem("jalrakshak-scenario") || "normal_supply");
  const [scenarioVariant, setScenarioVariant] = useState(() => localStorage.getItem("jalrakshak-variant") || "variant-1");
  const [data, setData] = useState({});
  const [datasets, setDatasets] = useState([]);
  const [apiStatus, setApiStatus] = useState("connecting");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);
  const [mobileOpen, setMobileOpen] = useState(false);
  const [selectedPipe, setSelectedPipe] = useState(null);
  const [selectedNode, setSelectedNode] = useState(null);
  const [sensorFilter, setSensorFilter] = useState("all");
  const [selectedSensor, setSelectedSensor] = useState(null);
  const [sensorHistory, setSensorHistory] = useState(null);
  const [alertFilter, setAlertFilter] = useState("all");
  const [analyticsHours, setAnalyticsHours] = useState(24);
  const [analyticsZone, setAnalyticsZone] = useState("all");
  const [analyticsPipe, setAnalyticsPipe] = useState("all");
  const [analyticsSensor, setAnalyticsSensor] = useState("all");
  const [datasetSearch, setDatasetSearch] = useState("");
  const [preview, setPreview] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [uploadResult, setUploadResult] = useState(null);
  const [toast, setToast] = useState("");
  const [performance, setPerformance] = useState(null);

  const loadData = useCallback(async (showLoader = false) => {
    if (showLoader) setLoading(true);
    try {
      const variantParam = encodeURIComponent(scenarioVariant);
      const analyticsParams = new URLSearchParams({ scenario, variant: scenarioVariant, hours: String(analyticsHours) });
      if (analyticsZone !== "all") analyticsParams.set("zone", analyticsZone);
      if (analyticsPipe !== "all") analyticsParams.set("pipe_id", analyticsPipe);
      if (analyticsSensor !== "all") analyticsParams.set("sensor_id", analyticsSensor);
      const analyticsUrl = `/api/analytics?${analyticsParams.toString()}`;
      const [health, dashboard, network, diagnosis, leaks, analytics, sensors, alerts, datasetList, supplyPhase, tankState] = await Promise.all([
        get("/api/health"),
        get(`${scenarioPath("/api/dashboard", scenario)}&variant=${variantParam}`),
        get(`${scenarioPath("/api/network", scenario)}&variant=${variantParam}`),
        get(`${scenarioPath("/api/diagnosis", scenario)}&variant=${variantParam}`),
        get(`${scenarioPath("/api/leaks", scenario)}&variant=${variantParam}`),
        get(analyticsUrl),
        get(`${scenarioPath("/api/sensors", scenario)}&variant=${variantParam}`),
        get(`${scenarioPath("/api/alerts", scenario)}&variant=${variantParam}`),
        get("/api/datasets"),
        get(`${scenarioPath("/api/intelligence/supply-phase", scenario)}&variant=${variantParam}`),
        get(`${scenarioPath("/api/intelligence/tank-state", scenario)}&variant=${variantParam}`),
      ]);
      setData({ dashboard, network, diagnosis, leaks, analytics, sensors, alerts, supplyPhase, tankState, performance });
      setDatasets(datasetList);
      setApiStatus(health.status === "ok" ? "connected" : "disconnected");
      setError("");
    } catch (requestError) {
      setApiStatus("disconnected");
      setError(requestError.message);
    } finally {
      setLoading(false);
    }
  }, [scenario, scenarioVariant, analyticsHours, analyticsZone, analyticsPipe, analyticsSensor]);

  useEffect(() => {
    if (page !== "leaks") return;
    let cancelled = false;
    get("/api/leaks/performance")
      .then((result) => { if (!cancelled) setPerformance(result); })
      .catch((requestError) => { if (!cancelled) setError(requestError.message); });
    return () => { cancelled = true; };
  }, [page]);

  useEffect(() => {
    if (!selectedSensor) return;
    let cancelled = false;
    setSensorHistory(null);
    get(`/api/sensors/${encodeURIComponent(selectedSensor)}/history?scenario=${encodeURIComponent(scenario)}&variant=${encodeURIComponent(scenarioVariant)}&hours=168`)
      .then((history) => { if (!cancelled) setSensorHistory(history); })
      .catch((requestError) => { if (!cancelled) setError(requestError.message); });
    return () => { cancelled = true; };
  }, [scenario, scenarioVariant, selectedSensor]);

  useEffect(() => {
    localStorage.setItem("jalrakshak-scenario", scenario);
    localStorage.setItem("jalrakshak-variant", scenarioVariant);
    loadData(true);
    const timer = window.setInterval(() => loadData(false), 20000);
    return () => window.clearInterval(timer);
  }, [scenario, scenarioVariant, loadData]);

  useEffect(() => {
    if (!toast) return undefined;
    const timer = window.setTimeout(() => setToast(""), 3200);
    return () => window.clearTimeout(timer);
  }, [toast]);

  const choosePage = (next) => { setPage(next); setMobileOpen(false); };
  const activeTitle = NAV_ITEMS.find((item) => item.id === page)?.label || "Overview";
  const scenarioName = SCENARIO_LABELS[scenario] || datasets.find((item) => item.id === scenario)?.name || scenario;
  const activeDataset = datasets.find((item) => item.id === scenario);
  const acknowledge = async (id) => {
    try {
      await request(`/api/alerts/${encodeURIComponent(id)}/acknowledge`, { method: "POST" });
      setToast("Alert acknowledged");
      await loadData();
    } catch (e) { setError(e.message); }
  };
  const openPreview = async (id) => {
    try { setPreview(await get(`/api/datasets/${encodeURIComponent(id)}/preview?limit=12`)); }
    catch (e) { setError(e.message); }
  };
  const uploadCsv = async (event) => {
    event.preventDefault();
    const file = event.currentTarget.elements.csv.files[0];
    if (!file) return;
    setUploading(true);
    try {
      const body = new FormData();
      body.append("file", file);
      const response = await request("/api/datasets/upload", { method: "POST", body });
      const result = await response.json();
      setUploadResult(result);
      setToast(`Validated ${result.record_count} rows in ${result.name}`);
      await loadData();
      event.target.reset();
    } catch (e) { setError(e.message); }
    finally { setUploading(false); }
  };
  const activateDataset = async (datasetId, mapping) => {
    try {
      const response = await request(`/api/datasets/${encodeURIComponent(datasetId)}/activate`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(mapping),
      });
      const activated = await response.json();
      setScenario(datasetId);
      setScenarioVariant("variant-1");
      localStorage.setItem("jalrakshak-scenario", datasetId);
      setToast(`Activated ${activated.name}`);
      await loadData(true);
    } catch (e) {
      setError(e.message);
    }
  };
  const visibleDatasets = datasets.filter((item) => `${item.name} ${item.scenario} ${item.source}`.toLowerCase().includes(datasetSearch.toLowerCase()));

  return (
    <div className="app-shell">
      <aside className={`sidebar ${mobileOpen ? "sidebar-open" : ""}`}>
        <div className="brand"><div className="brand-mark"><Droplets size={21} /></div><div className="brand-copy"><strong>JAL<span>RAKSHAK</span></strong><small>WATER INTELLIGENCE</small></div><button className="mobile-close icon-button" onClick={() => setMobileOpen(false)} aria-label="Close menu"><X size={18} /></button></div>
        <div className="workspace-label">COMMAND CENTRE</div>
        <nav className="nav-list" aria-label="Main navigation">
          {NAV_ITEMS.map(({ id, label, icon: Icon }) => <button key={id} className={`nav-item ${page === id ? "nav-active" : ""}`} onClick={() => choosePage(id)}><Icon size={17} strokeWidth={1.8} /><span>{label}</span>{id === "alerts" && data.alerts?.length > 0 && <i className="nav-alert-dot" />}</button>)}
        </nav>
        <div className="sidebar-spacer" />
        <div className="sidebar-system"><div className="system-orbit"><ShieldCheck size={18} /></div><div><strong>Network status</strong><span><i className={`status-indicator ${apiStatus === "connected" ? "connected" : ""}`} />{apiStatus === "connected" ? "API connected" : apiStatus === "connecting" ? "Connecting…" : "API unavailable"}</span></div></div>
        <div className="sidebar-footer"><span>JALRAKSHAK <b>v1.0.0</b></span><span>DEMO ENVIRONMENT</span></div>
      </aside>
      {mobileOpen && <button className="mobile-scrim" onClick={() => setMobileOpen(false)} aria-label="Close navigation" />}
      <main className="main-area">
        <header className="topbar">
          <div className="topbar-left"><button className="mobile-menu icon-button" onClick={() => setMobileOpen(true)} aria-label="Open navigation"><Menu size={19} /></button><div className="breadcrumbs"><span>Workspace</span><ChevronRight size={13} /><strong>{activeTitle}</strong></div></div>
          <div className="topbar-actions">
            <div className={`connection-pill ${apiStatus}`}><span className="pulse-dot" />{apiStatus === "connected" ? "System online" : apiStatus === "connecting" ? "Connecting" : "Connection lost"}</div>
            <label className="scenario-select" title="Switch the active system scenario"><span>ACTIVE DATASET</span><select value={scenario} onChange={(event) => { setScenario(event.target.value); setScenarioVariant("variant-1"); }}>{Object.entries(SCENARIO_LABELS).map(([id, name]) => <option key={id} value={id}>{name}</option>)}{datasets.filter((item) => item.scenario === "uploaded").map((item) => <option key={item.id} value={item.id}>{item.name}</option>)}</select><ChevronDown size={13} /></label>
            {!scenario.startsWith("upload-") && <label className="scenario-select" title="Switch the active simulation variant"><span>VARIANT</span><select value={scenarioVariant} onChange={(event) => setScenarioVariant(event.target.value)}>{["variant-1","variant-2","variant-3"].map((variant) => <option key={variant} value={variant}>{variant}</option>)}</select><ChevronDown size={13} /></label>}
            <button className="icon-button topbar-refresh" onClick={() => loadData(true)} aria-label="Refresh data" title="Refresh data"><RefreshCw size={15} /></button>
          </div>
        </header>
        <div className="content-area">
          {error && <div className="connection-banner"><Server size={16} /><div><strong>Data service unavailable</strong><span>{error}</span></div><button className="button button-small" onClick={() => loadData(true)}><RefreshCw size={13} /> Retry</button><button className="banner-dismiss" onClick={() => setError("")} aria-label="Dismiss"><X size={15} /></button></div>}
          <div className="scenario-banner"><div className="scenario-mark"><Activity size={15} /></div><span><b>{scenarioName}</b><i> {activeDataset?.source || "Deterministic topology-aware demonstration model"} · Not live sensor telemetry</i></span><span className="data-freshness"><CircleDot size={12} /> Updated {data.dashboard?.generated_at ? formatTime(data.dashboard.generated_at) : "—"}</span></div>
          {loading && !data.dashboard ? <LoadingState /> : (
            <>
              {page === "overview" && <Overview data={data} onNavigate={choosePage} onSelectPipe={(id) => { setSelectedPipe(id); setSelectedNode(null); }} onSelectNode={(id) => { setSelectedPipe(null); setSelectedNode(id); }} />}
              {page === "network" && <NetworkPage data={data} selectedPipe={selectedPipe} selectedNode={selectedNode} setSelectedPipe={(id) => { setSelectedPipe(id); setSelectedNode(null); }} setSelectedNode={(id) => { setSelectedNode(id); setSelectedPipe(null); }} />}
              {page === "diagnosis" && <DiagnosisPage data={data} />}
              {page === "leaks" && <LeakPage data={data} performance={performance} selectedPipe={selectedPipe} setSelectedPipe={setSelectedPipe} />}
              {page === "analytics" && <AnalyticsPage data={data} hours={analyticsHours} setHours={setAnalyticsHours} zone={analyticsZone} setZone={setAnalyticsZone} pipe={analyticsPipe} setPipe={setAnalyticsPipe} sensor={analyticsSensor} setSensor={setAnalyticsSensor} />}
              {page === "sensors" && <SensorsPage sensors={data.sensors || []} filter={sensorFilter} setFilter={setSensorFilter} selectedSensor={selectedSensor} history={sensorHistory} onSelectSensor={setSelectedSensor} />}
              {page === "alerts" && <AlertsPage alerts={data.alerts || []} filter={alertFilter} setFilter={setAlertFilter} acknowledge={acknowledge} />}
              {page === "datasets" && <DatasetsPage datasets={visibleDatasets} search={datasetSearch} setSearch={setDatasetSearch} scenario={scenario} setScenario={setScenario} openPreview={openPreview} uploadCsv={uploadCsv} uploading={uploading} uploadResult={uploadResult} activateDataset={activateDataset} />}
            </>
          )}
          <footer className="page-footer"><span>© 2026 JALRAKSHAK · Water network intelligence</span><span>Simulation mode · No physical sensors connected</span></footer>
        </div>
      </main>
      {preview && <PreviewModal preview={preview} onClose={() => setPreview(null)} />}
      {toast && <div className="toast"><CheckCircle2 size={16} />{toast}</div>}
    </div>
  );
}

function Overview({ data, onNavigate, onSelectPipe, onSelectNode }) {
  const k = data.dashboard?.kpis || {};
  const pressure = data.analytics?.pressure_series || [];
  const flows = data.analytics?.flow_series || [];
  const alert = data.alerts?.[0];
  return <>
    <SectionTitle eyebrow="UTILITY OVERVIEW" title="Network command centre" subtitle="A unified view of hydraulic conditions, system health and operational signals." action={<div className="live-label"><span className="pulse-dot" />SIMULATION FEED <span>·</span> 20s refresh</div>} />
    <div className="metric-grid">
      <MetricCard icon={GitBranch} label="Monitored pipelines" value={k.pipelines ?? "—"} unit="pipes" note="Across 4 supply zones" />
      <MetricCard icon={CircleDot} label="Network nodes" value={k.nodes ?? "—"} unit="nodes" note="Reservoir · junction · tank" tone="cyan" />
      <MetricCard icon={Radio} label="Active sensors" value={`${k.sensors_online ?? "—"}/${k.sensors_total ?? "—"}`} unit="" note={k.sensors_total && k.sensors_online < k.sensors_total ? `${k.sensors_total - k.sensors_online} sensor needs attention` : "All available sensors online"} tone={k.sensors_online < k.sensors_total ? "amber" : "green"} />
      <MetricCard icon={Gauge} label="Average pressure" value={k.average_pressure_m ?? "—"} unit="m" note="Network head · latest interval" tone="cyan" />
      <MetricCard icon={Waves} label="Water flow" value={k.flow_lps ?? "—"} unit="L/s" note="Aggregate instrument readings" />
      <MetricCard icon={Droplets} label="Estimated water loss" value={k.estimated_loss_lps ?? "—"} unit="L/s" note={k.estimated_loss_lps ? "Scenario estimate · verify in field" : "No scenario loss estimate"} tone={k.estimated_loss_lps ? "red" : "muted"} />
      <MetricCard icon={AlertOctagon} label="Suspected leaks" value={k.active_leaks ?? "—"} unit="pipes" note="Algorithmic suspicion · unconfirmed" tone={k.active_leaks ? "red" : "green"} />
      <MetricCard icon={ShieldCheck} label="Network health" value={k.health ?? "—"} unit="" note={k.health === "Stable" ? "Within scenario envelope" : "Review active scenario signals"} tone={k.health === "Stable" ? "green" : "amber"} />
    </div>
    <div className="overview-grid">
      <Panel title="Hydraulic network" subtitle={`${data.network?.nodes?.length || 0} nodes · ${data.network?.pipes?.length || 0} pipelines`} className="map-panel" action={<button className="text-link" onClick={() => onNavigate("network")}>Open monitor <ChevronRight size={14} /></button>}>
        {data.network ? <NetworkMap network={data.network} leaks={data.leaks} compact onSelectPipe={(id) => { onSelectPipe(id); onNavigate("network"); }} onSelectNode={(id) => { onSelectNode(id); onNavigate("network"); }} /> : <EmptyState title="No topology available" text="Connect to the backend to load the sample network." />}
      </Panel>
      <div className="overview-right">
        <Panel title="Network health" subtitle="Pipeline operating status"><HealthSummary health={data.dashboard?.network_health} /></Panel>
        <Panel title="Current diagnosis" subtitle="Scenario-driven analysis" action={<button className="text-link" onClick={() => onNavigate("diagnosis")}>Details <ChevronRight size={14} /></button>}>
          {data.diagnosis ? <DiagnosisSummary diagnosis={data.diagnosis} /> : <EmptyState title="No diagnosis" text="Waiting for analysis results." />}
        </Panel>
      </div>
      <Panel title="Pressure trend" subtitle="Average network pressure · metres of head" action={<button className="text-link" onClick={() => onNavigate("analytics")}>Full analytics <ChevronRight size={14} /></button>}>
        <TrendChart data={pressure} xKey="label" series={[{ key: "pressure_m", name: "Pressure", color: CHART_COLORS.cyan, unit: "m" }]} unit="m" />
      </Panel>
      <Panel title="Flow profile" subtitle="Aggregate measured flow · litres per second">
        <TrendChart data={flows} xKey="label" series={[{ key: "flow_lps", name: "Flow", color: CHART_COLORS.lime, unit: "L/s" }]} unit="L/s" />
      </Panel>
      <Panel title="Recent alert" subtitle="Most recent scenario notification" action={<button className="text-link" onClick={() => onNavigate("alerts")}>All alerts <ChevronRight size={14} /></button>}>
        {alert ? <AlertRow alert={alert} /> : <EmptyState icon={Bell} title="No alerts" text="No active notifications for this scenario." />}
      </Panel>
      <Panel title="Sensor connectivity" subtitle="Reporting instruments">
        <SensorSummary sensors={data.sensors || []} />
      </Panel>
      <Panel title="Supply phase & tank state" subtitle="Scenario intelligence summary">
        <div className="supply-tank-summary"><div><span className="supply-mini-icon"><Waves size={15} /></span><div><small>SUPPLY PHASE</small><b>{data.supplyPhase?.phase || "—"}</b><span>{data.supplyPhase?.mean_supply_lps ?? "—"} L/s modeled supply</span></div></div><div><span className="supply-mini-icon tank-mini-icon"><Droplets size={15} /></span><div><small>STORAGE TANK T-01</small><b>{data.tankState?.state || "—"}</b><span>{data.tankState?.level_m ?? "—"} m · 24h Δ {data.tankState?.change_24h_m ?? "—"} m</span></div></div></div>
      </Panel>
    </div>
  </>;
}

function HealthSummary({ health = {} }) {
  const items = [
    ["normal", "Normal", health.normal || 0], ["warning", "Warning", health.warning || 0],
    ["abnormal", "Abnormal", health.abnormal || 0], ["leak", "Suspected leak", health.leak || 0],
    ["unavailable", "Unavailable", health.unavailable || 0],
  ];
  const total = Object.values(health).reduce((sum, n) => sum + n, 0) || 1;
  return <div className="health-summary"><div className="health-bar">{items.map(([key, label, value]) => <span key={key} style={{ width: `${Math.max(value / total * 100, value ? 2 : 0)}%`, background: ({ normal: CHART_COLORS.lime, warning: CHART_COLORS.amber, abnormal: "#ff8b45", leak: CHART_COLORS.red, unavailable: "#637483" })[key] }} title={`${label}: ${value}`} />)}</div><div className="health-legend">{items.map(([key, label, value]) => <div key={key}><i className={`legend-dot ${key}`} /><span>{label}</span><b>{value}</b></div>)}</div></div>;
}

function DiagnosisSummary({ diagnosis }) {
  return <div className="diagnosis-summary"><div className="diagnosis-summary-head"><span className={`severity-icon severity-${diagnosis.severity}`}><Sparkles size={16} /></span><div><Tag tone={statusColor(diagnosis.severity)} dot>{diagnosis.severity === "critical" ? "Critical" : diagnosis.severity === "warning" ? "Warning" : diagnosis.severity === "info" ? "Informational" : "Normal"}</Tag><h3>{diagnosis.title}</h3></div></div><p>{diagnosis.explanation}</p><div className="summary-meta"><span><GitBranch size={13} />{diagnosis.affected_component}</span><span><CircleDot size={13} />{diagnosis.affected_zone} zone</span></div></div>;
}

function AlertRow({ alert }) {
  return <div className="recent-alert"><span className={`alert-icon alert-${alert.severity}`}><AlertTriangle size={16} /></span><div className="alert-copy"><div className="alert-row-title"><strong>{alert.title}</strong><Tag tone={statusColor(alert.severity)}>{alert.severity}</Tag></div><p>{alert.description}</p><span className="muted-small"><Clock3 size={12} />{formatTime(alert.timestamp)} · {alert.source}</span></div></div>;
}

function SensorSummary({ sensors }) {
  const online = sensors.filter((sensor) => sensor.status === "online").length;
  const faulty = sensors.filter((sensor) => sensor.health === "Fault suspected").length;
  const offline = sensors.length - online;
  return <div className="sensor-summary"><div className="sensor-stat"><span className="legend-dot normal" /><span>Online</span><b>{online}</b></div><div className="sensor-stat"><span className="legend-dot warning" /><span>Fault suspected</span><b>{faulty}</b></div><div className="sensor-stat"><span className="legend-dot unavailable" /><span>Offline / stale</span><b>{offline}</b></div></div>;
}

function NetworkPage({ data, selectedPipe, selectedNode, setSelectedPipe, setSelectedNode }) {
  const [statusFilter, setStatusFilter] = useState("all");
  const pipe = data.network?.pipes?.find((item) => item.id === selectedPipe);
  const node = data.network?.nodes?.find((item) => item.id === selectedNode);
  const nodeSensor = data.sensors?.find((item) => item.location === selectedNode && item.type === "Pressure");
  return <>
    <SectionTitle eyebrow="HYDRAULIC TOPOLOGY" title="Network monitor" subtitle="Explore topology, operating conditions and the latest modeled hydraulic readings." action={<Tag tone="cyan" dot>DEMO NETWORK · 8 NODES</Tag>} />
    <div className="network-page-grid"><Panel title="Distribution network" subtitle="Select a pipeline or node to inspect · arrows indicate flow direction" action={<label className="table-filter"><Filter size={13} /><select value={statusFilter} onChange={(event) => setStatusFilter(event.target.value)}><option value="all">All statuses</option><option value="normal">Normal</option><option value="warning">Warning</option><option value="abnormal">Abnormal</option><option value="leak">Suspected leak</option><option value="unavailable">Unavailable</option></select></label>} className="full-map-panel"><NetworkMap network={data.network} leaks={data.leaks} selectedPipe={selectedPipe} selectedNode={selectedNode} statusFilter={statusFilter} onSelectPipe={setSelectedPipe} onSelectNode={setSelectedNode} /></Panel>
      <Panel title={pipe ? "Pipeline detail" : node ? "Node detail" : "Component detail"} subtitle={pipe ? `${pipe.id} · ${pipe.zone} zone` : node ? `${node.id} · ${node.name}` : "Select a pipeline or node on the network"} className="detail-panel">
        {pipe ? <div className="detail-list"><Detail label="Operating status"><Tag tone={statusColor(pipe.status)} dot>{pipe.status}</Tag></Detail><Detail label="Route">{pipe.from} <ArrowDownRight size={13} /> {pipe.to}</Detail><Detail label="Flow rate">{pipe.flow_lps == null ? "No fresh reading" : `${pipe.flow_lps} L/s`}</Detail><Detail label="Pressure at end node">{pipe.pressure_m} m</Detail><Detail label="Diameter / length">{pipe.diameter_mm} mm / {(pipe.length_m / 1000).toFixed(2)} km</Detail><Detail label="Flow sensor">FS-{pipe.id} · {pipe.sensor_status}</Detail><Detail label="Sensor reading">{pipe.sensor_fault ? "Instrument fault suspected" : pipe.sensor_status === "offline" ? "Unavailable" : "Available"}</Detail><Detail label="Last updated">{formatTime(pipe.timestamp)}</Detail></div> : node ? <div className="detail-list"><Detail label="Node type">{node.type}</Detail><Detail label="Pressure">{node.pressure_m} m</Detail><Detail label="Demand">{node.demand_lps} L/s</Detail><Detail label="Operating status"><Tag tone={statusColor(node.status)} dot>{node.status}</Tag></Detail><Detail label="Connected pipelines">{node.connected_pipes.join(", ") || "None"}</Detail><Detail label="Pressure sensor">{nodeSensor ? `${nodeSensor.id} · ${nodeSensor.status}` : "No pressure sensor"}</Detail><Detail label="Sensor reading">{nodeSensor?.reading == null ? "Unavailable" : `${nodeSensor.reading} ${nodeSensor.unit}`}</Detail></div> : <EmptyState icon={GitBranch} title="No component selected" text="Select a pipe to view flow details, or a node to view pressure, demand and connected pipelines." />}
      </Panel>
      <Panel title="Pipeline register" subtitle={`${data.network?.pipes?.length || 0} monitored links`} className="wide-panel"><div className="table-wrap"><table><thead><tr><th>Pipeline</th><th>From → To</th><th>Zone</th><th>Flow</th><th>Pressure</th><th>Status</th></tr></thead><tbody>{data.network?.pipes?.map((item) => <tr key={item.id} className={selectedPipe === item.id ? "selected-row" : ""} onClick={() => setSelectedPipe(item.id)}><td><b>{item.id}</b></td><td>{item.from} → {item.to}</td><td>{item.zone}</td><td>{item.flow_lps == null ? "—" : `${item.flow_lps} L/s`}</td><td>{item.pressure_m} m</td><td><Tag tone={statusColor(item.status)} dot>{item.status}</Tag></td></tr>)}</tbody></table></div></Panel>
    </div>
  </>;
}

function Detail({ label, children }) { return <div className="detail-row"><span>{label}</span><b>{children}</b></div>; }

function DiagnosisPage({ data }) {
  const diagnosis = data.diagnosis;
  if (!diagnosis) return <EmptyState title="No diagnosis available" text="The backend has not returned an analysis." />;
  return <>
    <SectionTitle eyebrow="INTELLIGENCE & REASONING" title="Cause diagnosis" subtitle="Rule-based competing-cause analysis with supporting scenario evidence. Causes are suspected, not confirmed." action={<Tag tone="amber" dot>RULE-BASED ANALYSIS</Tag>} />
    <div className="diagnosis-page-grid">
      <Panel title="Detected operating condition" subtitle="Latest diagnosis for the selected dataset" className="diagnosis-main"><div className="diagnosis-hero"><div className={`diagnosis-hero-icon severity-${diagnosis.severity}`}><Sparkles size={22} /></div><div><Tag tone={statusColor(diagnosis.severity)} dot>{diagnosis.severity.toUpperCase()}</Tag><h2>{diagnosis.title}</h2><p>{diagnosis.explanation}</p></div></div><div className="diagnosis-facts"><Detail label="Affected zone">{diagnosis.affected_zone}</Detail><Detail label="Affected component">{diagnosis.affected_component}</Detail><Detail label="Detected">{formatTime(diagnosis.detected_at)}</Detail><Detail label="Confidence interpretation">{diagnosis.confidence_type}</Detail></div></Panel>
      <Panel title="Competing possible causes" subtitle="Likelihood is rule-derived; it is not a calibrated probability"><div className="cause-list">{diagnosis.causes?.length ? diagnosis.causes.map((cause) => <div className="cause-item" key={cause.name}><div className="cause-top"><div><span className="cause-marker"><CircleDot size={14} /></span><strong>{cause.name}</strong><Tag tone="amber">SUSPECTED</Tag></div><b>{Math.round(cause.likelihood * 100)}%</b></div><div className="cause-track"><span style={{ width: `${Math.max(2, cause.likelihood * 100)}%` }} /></div><p>{cause.evidence}</p></div>) : <EmptyState title="No competing cause indicated" text="The selected normal scenario has no active diagnosis." />}</div></Panel>
      <Panel title="Pressure evidence" subtitle="12-hour network average vs normal-scenario baseline · m" className="wide-panel"><TrendChart data={diagnosis.evidence || []} xKey="label" series={[{ key: "pressure_m", name: "Observed", color: CHART_COLORS.cyan, unit: "m" }, { key: "expected_pressure_m", name: "Baseline", color: CHART_COLORS.muted, unit: "m", dashed: true }]} unit="m" /></Panel>
      <Panel title="Flow evidence" subtitle="Aggregate indicated flow vs baseline · L/s"><TrendChart data={diagnosis.evidence || []} xKey="label" series={[{ key: "flow_lps", name: "Observed", color: CHART_COLORS.lime, unit: "L/s" }, { key: "expected_flow_lps", name: "Baseline", color: CHART_COLORS.muted, unit: "L/s", dashed: true }]} unit="L/s" /></Panel>
      <Panel title="Sensor evidence & interpretation" subtitle="Relevant instrument status and model scope"><div className="diagnosis-sensor-evidence">{diagnosis.sensor_evidence?.map((sensor) => <div className="evidence-sensor" key={sensor.id}><span className={`legend-dot ${sensor.status === "online" ? sensor.health === "Healthy" ? "normal" : "warning" : "unavailable"}`} /><div><b>{sensor.id} · {sensor.type}</b><span>{sensor.location} · {sensor.reading == null ? "No fresh reading" : `${sensor.reading} ${sensor.unit}`} · {sensor.health}</span></div><Tag tone={sensor.status === "online" ? sensor.health === "Healthy" ? "green" : "amber" : "muted"}>{sensor.status}</Tag></div>)}</div><ul className="note-list"><li>Evidence is generated from the selected scenario, not from physical field sensors.</li><li>Pressure and flow symptoms can have competing causes; validate sensor health and supply conditions first.</li><li>Predicted leakage is not a confirmed physical leak. Field investigation is required before intervention.</li><li>Likelihood values are explanatory rule weights and have not been calibrated against utility events.</li></ul></Panel>
    </div>
  </>;
}

function LeakPage({ data, performance, selectedPipe, setSelectedPipe }) {
  const leaks = data.leaks || [];
  const [candidateFilter, setCandidateFilter] = useState("all");
  const visibleLeaks = leaks.filter((item) => candidateFilter === "all" || (candidateFilter === "high" ? item.score >= 50 : item.score < 50));
  return <>
    <SectionTitle eyebrow="HYDRAULIC LEAK DETECTION" title="Leak localization" subtitle="Ranked candidate pipes based on scenario pressure and flow residuals." action={<Tag tone="red" dot>ALL RESULTS ARE SUSPECTED</Tag>} />
    <div className="leak-overview-strip"><div><span className="strip-icon"><GitBranch size={17} /></span><div><b>{leaks.length}</b><small>pipes flagged for review</small></div></div><div><span className="strip-icon strip-red"><AlertOctagon size={17} /></span><div><b>{leaks.filter((item) => item.score >= 50).length}</b><small>high suspicion · unconfirmed</small></div></div><div><span className="strip-icon strip-cyan"><Droplets size={17} /></span><div><b>{data.dashboard?.kpis?.estimated_loss_lps || 0} L/s</b><small>scenario loss estimate</small></div></div><div className="strip-note"><AlertTriangle size={15} />Algorithmic predictions require field validation. Simulated leak ground truth applies only to this demonstration scenario.</div></div>
    <div className="leak-page-grid"><Panel title="Hydraulic network" subtitle="Suspected locations highlighted in red" className="leak-map-panel"><NetworkMap network={data.network} leaks={leaks} selectedPipe={selectedPipe} onSelectPipe={setSelectedPipe} /></Panel>
      <Panel title="Candidate ranking" subtitle="Select a row to highlight its pipeline" action={<label className="table-filter"><Filter size={13} /><select value={candidateFilter} onChange={(event) => setCandidateFilter(event.target.value)}><option value="all">All candidates</option><option value="high">High suspicion · 50+</option><option value="review">Review · under 50</option></select></label>} className="ranking-panel"><div className="ranking-list">{visibleLeaks.length ? visibleLeaks.map((item, index) => <button className={`ranking-card ${selectedPipe === item.pipe_id ? "ranking-selected" : ""}`} key={item.pipe_id} onClick={() => setSelectedPipe(item.pipe_id)}><span className="rank-index">{String(index + 1).padStart(2, "0")}</span><div className="rank-content"><div className="rank-title"><strong>{item.pipe_id}</strong><Tag tone={item.score >= 50 ? "red" : "amber"}>{item.status}</Tag><b>{item.score.toFixed(1)}<small> / 100</small></b></div><div className="rank-meter"><span className={item.score >= 50 ? "rank-high" : ""} style={{ width: `${item.score}%` }} /></div><div className="rank-meta"><span>{item.zone} zone</span><span>{item.pressure_m} m</span><span>{item.flow_lps == null ? "—" : `${item.flow_lps} L/s`}</span></div><ul>{item.evidence.map((reason) => <li key={reason}>{reason}</li>)}</ul></div></button>) : <EmptyState icon={ShieldCheck} title={leaks.length ? "No candidates in this filter" : "No suspected leaks"} text={leaks.length ? "Choose another score filter to view remaining candidates." : "The current scenario did not produce a candidate above the investigation threshold."} />}</div></Panel>
      <Panel title="Localization performance" subtitle={performance ? `${performance.sample_count} evaluated samples` : "Insufficient evaluation data"}>
        {performance ? <div className="analytics-kpis">
          <MetricCard icon={Activity} label="Top-1 accuracy" value={performance.top1_accuracy ?? "—"} unit="" note="Ground-truth leakage variants" tone="cyan" />
          <MetricCard icon={Activity} label="Top-3 accuracy" value={performance.top3_accuracy ?? "—"} unit="" note="Ground-truth leakage variants" tone="cyan" />
          <MetricCard icon={ShieldCheck} label="Precision" value={performance.precision ?? "—"} unit="" note="Detection threshold 50/100" />
          <MetricCard icon={ShieldCheck} label="Recall" value={performance.recall ?? "—"} unit="" note="Detection threshold 50/100" />
        </div> : <EmptyState title="Insufficient evaluation data" text="At least one independently held-out positive and negative sample is required." />}
      </Panel>
      <Panel title="Detection method" subtitle="Transparent interpretation"><div className="method-card"><div className="method-icon"><Activity size={18} /></div><div><b>Hydraulic residual rules</b><p>Candidate scores compare scenario pressure and flow signatures to built-in network baselines. Scores are ranked suspicion weights—not leak probabilities.</p></div></div><div className="method-foot"><CheckCircle2 size={14} />Known simulated location: {scenarioLeakTruth(data) || "None for this scenario"}</div></Panel>
    </div>
  </>;
}

function scenarioLeakTruth(data) {
  return data.diagnosis?.scenario === "simulated_leakage"
    ? `${data.diagnosis.affected_component || "Unknown"} (simulated ground truth)`
    : null;
}

function AnalyticsPage({ data, hours, setHours, zone, setZone, pipe, setPipe, sensor, setSensor }) {
  const rows = data.analytics?.pressure_series || [];
  return <>
    <SectionTitle eyebrow="HYDRAULIC PERFORMANCE" title="Network analytics" subtitle={`Pressure, flow, demand balance and scenario anomalies · ${hours}-hour window.`} />
    <div className="analytics-filterbar"><Filter size={14} /><label>TIME RANGE<select value={hours} onChange={(event) => setHours(Number(event.target.value))}><option value="168">Last 7 days</option><option value="72">Last 3 days</option><option value="24">Last 24 hours</option><option value="12">Last 12 hours</option><option value="6">Last 6 hours</option></select></label><label>SUPPLY ZONE<select value={zone} onChange={(event) => setZone(event.target.value)}><option value="all">All zones</option>{(data.network?.zones || []).map((item) => <option key={item} value={item}>{item}</option>)}</select></label><label>PIPELINE<select value={pipe} onChange={(event) => setPipe(event.target.value)}><option value="all">All pipelines</option>{(data.network?.pipes || []).map((item) => <option key={item.id} value={item.id}>{item.id}</option>)}</select></label><label>SENSOR<select value={sensor} onChange={(event) => setSensor(event.target.value)}><option value="all">All sensors</option>{(data.sensors || []).map((item) => <option key={item.id} value={item.id}>{item.id}</option>)}</select></label></div>
    <div className="analytics-kpis"><MetricCard icon={Gauge} label="Mean pressure" value={mean(rows, "pressure_m")} unit="m" note="Across available network points" tone="cyan" /><MetricCard icon={Waves} label="Mean aggregate flow" value={mean(rows, "flow_lps")} unit="L/s" note="Summed pipe meter readings" /><MetricCard icon={Droplets} label="Mean demand" value={mean(rows, "demand_lps")} unit="L/s" note="Modeled junction demand" tone="amber" /><MetricCard icon={AlertTriangle} label="Anomaly intervals" value={rows.filter((row) => row.abnormal).length} unit="of 24" note="Scenario-labeled interval count" tone="red" /></div>
    <div className="analytics-grid"><Panel title="Pressure vs. time" subtitle="Network average · metres of head" className="wide-panel"><TrendChart data={rows} xKey="label" series={[{ key: "pressure_m", name: "Pressure", color: CHART_COLORS.cyan, unit: "m" }]} unit="m" /></Panel><Panel title="Flow vs. time" subtitle="Aggregate indicated flow · L/s"><TrendChart data={rows} xKey="label" series={[{ key: "flow_lps", name: "Flow", color: CHART_COLORS.lime, unit: "L/s" }]} unit="L/s" /></Panel><Panel title="Supply and demand" subtitle="Modeled source supply / junction demand · L/s" className="wide-panel"><TrendChart data={rows} xKey="label" series={[{ key: "supply_lps", name: "Supply", color: CHART_COLORS.cyan, unit: "L/s" }, { key: "demand_lps", name: "Demand", color: CHART_COLORS.amber, unit: "L/s" }]} unit="L/s" /></Panel><Panel title="Scenario status" subtitle="Intervals labeled by scenario"><div className="anomaly-chart"><div className="anomaly-legend"><span><i className="legend-dot normal" />Normal interval</span><span><i className="legend-dot leak" />Scenario abnormality</span></div><div className="anomaly-bars">{rows.map((row, index) => <span key={`${row.time}-${index}`} className={row.abnormal ? "anomaly-on" : ""} title={`${row.label}: ${row.abnormal ? "scenario abnormality" : "baseline"}`} />)}</div><div className="anomaly-axis"><span>{hours} h ago</span><span>Now</span></div></div></Panel><Panel title="Data provenance" subtitle="Current chart interpretation"><div className="provenance-box"><FileText size={17} /><div><b>{data.analytics?.source || "Scenario dataset"}</b><p>Chart values come from the selected scenario. Simulated hydraulic data is not live sensor telemetry or historical utility data.</p></div></div><button className="button button-secondary" onClick={() => data.analytics && downloadJsonCsv(rows)}><Download size={14} />Export chart data</button></Panel></div>
  </>;
}

function mean(rows, key) {
  if (!rows.length) return "—";
  const values = rows.map((row) => Number(row[key])).filter(Number.isFinite);
  return values.length ? (values.reduce((a, b) => a + b, 0) / values.length).toFixed(1) : "—";
}

function downloadJsonCsv(rows) {
  if (!rows.length) return;
  const keys = Object.keys(rows[0]);
  const csv = [keys.join(","), ...rows.map((row) => keys.map((key) => `"${String(row[key] ?? "").replaceAll('"', '""')}"`).join(","))].join("\r\n");
  const anchor = document.createElement("a");
  anchor.href = URL.createObjectURL(new Blob([csv], { type: "text/csv" }));
  anchor.download = "jalrakshak-analytics.csv";
  anchor.click();
  URL.revokeObjectURL(anchor.href);
}

function SensorsPage({ sensors, filter, setFilter, selectedSensor, history, onSelectSensor }) {
  const list = filter === "all" ? sensors : sensors.filter((sensor) => filter === "online" ? sensor.status === "online" : sensor.health === "Fault suspected" || sensor.status !== "online");
  return <>
    <SectionTitle eyebrow="INSTRUMENTATION" title="Sensor monitoring" subtitle="Instrument readings, connectivity and data quality indicators." action={<div className="filter-chip"><Radio size={14} />{sensors.filter((sensor) => sensor.status === "online").length} / {sensors.length} reporting</div>} />
    <div className="sensor-overview"><div className="sensor-summary-card"><span className="sensor-big-icon"><Radio size={19} /></span><div><b>{sensors.filter((item) => item.status === "online").length}</b><span>Online</span></div><div className="sensor-mini-bar"><i style={{ width: `${sensors.length ? sensors.filter((item) => item.status === "online").length / sensors.length * 100 : 0}%` }} /></div><small>Communication status is simulated for this dataset.</small></div><div className="sensor-summary-card"><span className="sensor-big-icon amber-bg"><SlidersHorizontal size={19} /></span><div><b>{sensors.filter((item) => item.health === "Fault suspected").length}</b><span>Fault suspected</span></div><small>Sensor faults are distinguished from hydraulic scenario anomalies.</small></div><div className="sensor-summary-card"><span className="sensor-big-icon muted-bg"><Radio size={19} /></span><div><b>{sensors.filter((item) => item.status !== "online").length}</b><span>Offline / missing</span></div><small>Missing values remain missing; they are not interpreted as zero.</small></div></div>
    <Panel title="Sensor register" subtitle={`${list.length} instruments · select a sensor for history`} action={<label className="table-filter"><Filter size={13} /><select value={filter} onChange={(event) => setFilter(event.target.value)}><option value="all">All sensors</option><option value="online">Online</option><option value="attention">Needs attention</option></select></label>}><div className="table-wrap"><table><thead><tr><th>Sensor ID</th><th>Type</th><th>Location</th><th>Current reading</th><th>Health</th><th>Connectivity</th><th>Last communication</th></tr></thead><tbody>{list.map((sensor) => <tr key={sensor.id} className={selectedSensor === sensor.id ? "selected-row" : ""} onClick={() => onSelectSensor(sensor.id)}><td><b>{sensor.id}</b></td><td>{sensor.type}</td><td>{sensor.location}</td><td>{sensor.reading == null ? "Missing" : `${sensor.reading} ${sensor.unit}`}</td><td><Tag tone={sensor.health === "Healthy" ? "green" : "amber"} dot>{sensor.health}</Tag></td><td><Tag tone={sensor.status === "online" ? "green" : "muted"} dot>{sensor.status}</Tag></td><td>{sensor.last_seen ? formatTime(sensor.last_seen) : "No recent signal"}</td></tr>)}</tbody></table>{!list.length && <EmptyState title="No sensors match" text="Change the sensor filter to see more instruments." />}</div></Panel>
    {selectedSensor && <Panel title={`Reading history · ${selectedSensor}`} subtitle="Up to 7 days · missing communication remains blank">{history?.readings ? <TrendChart data={history.readings.map((row) => ({ ...row, label: new Date(row.timestamp).toLocaleDateString([], { month: "short", day: "numeric" }) + " " + new Date(row.timestamp).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }) }))} xKey="label" series={[{ key: "value", name: `${selectedSensor} (${history.unit})`, color: CHART_COLORS.cyan, unit: history.unit }]} unit={history.unit} /> : <LoadingState />}</Panel>}
  </>;
}

function AlertsPage({ alerts, filter, setFilter, acknowledge }) {
  const filtered = alerts.filter((alert) => filter === "all" || (filter === "active" ? !alert.acknowledged : alert.severity === filter));
  return <>
    <SectionTitle eyebrow="EVENT MANAGEMENT" title="Alerts & notifications" subtitle="Scenario-generated alerts with persistent acknowledgement status." action={<Tag tone="cyan">{alerts.filter((item) => !item.acknowledged).length} UNACKNOWLEDGED</Tag>} />
    <div className="alert-filter-row"><button className={`filter-tab ${filter === "all" ? "selected" : ""}`} onClick={() => setFilter("all")}>All alerts <b>{alerts.length}</b></button><button className={`filter-tab ${filter === "active" ? "selected" : ""}`} onClick={() => setFilter("active")}>Active <b>{alerts.filter((item) => !item.acknowledged).length}</b></button>{["critical", "warning", "info"].map((severity) => <button key={severity} className={`filter-tab ${filter === severity ? "selected" : ""}`} onClick={() => setFilter(severity)}>{severity[0].toUpperCase() + severity.slice(1)}</button>)}</div>
    <Panel title="Alert stream" subtitle="Active scenario alert history"><div className="alert-stream">{filtered.map((alert) => <div className={`alert-card ${alert.acknowledged ? "alert-acked" : ""}`} key={alert.id}><span className={`alert-icon alert-${alert.severity}`}><AlertTriangle size={17} /></span><div className="alert-card-main"><div className="alert-card-header"><h3>{alert.title}</h3><Tag tone={statusColor(alert.severity)} dot>{alert.severity}</Tag><span className="alert-time"><Clock3 size={12} />{formatTime(alert.timestamp)}</span></div><p>{alert.description}</p><div className="alert-reference"><span><GitBranch size={13} />{alert.component}</span>{alert.sensor_id && <span><Radio size={13} />{alert.sensor_id}</span>}<span><Sparkles size={13} />{alert.source} generated</span></div></div><div className="alert-action">{alert.acknowledged ? <Tag tone="green"><Check size={12} />Acknowledged</Tag> : <button className="button button-secondary button-small" onClick={() => acknowledge(alert.id)}>Acknowledge</button>}</div></div>)}{!filtered.length && <EmptyState icon={Bell} title="No alerts in this filter" text="There are no matching notifications for the selected scenario." />}</div></Panel>
    <div className="alert-note"><AlertTriangle size={15} />Alerts are generated from the active demonstration scenario. They are not operational alarms from physical infrastructure.</div>
  </>;
}

function DatasetsPage({ datasets, search, setSearch, scenario, setScenario, openPreview, uploadCsv, uploading, uploadResult, activateDataset }) {
  const [mapping, setMapping] = useState({
    timestamp: "timestamp",
    node_id: "node_id",
    pipe_id: "pipe_id",
    sensor_id: "sensor_id",
    pressure_m: "pressure_m",
    flow_lps: "flow_lps",
    demand_lps: "demand_lps",
    tank_level_m: "tank_level_m",
  });
  useEffect(() => {
    if (!uploadResult?.columns) return;
    const guess = (names, fallback) => names.find((name) => fallback.includes(name)) || "";
    const columns = uploadResult.columns;
    setMapping({
      timestamp: guess(columns, ["timestamp", "time", "datetime"]),
      node_id: guess(columns, ["node_id", "node", "junction_id"]),
      pipe_id: guess(columns, ["pipe_id", "pipe", "link_id"]),
      sensor_id: guess(columns, ["sensor_id", "sensor"]),
      pressure_m: guess(columns, ["pressure_m", "pressure", "head_m"]),
      flow_lps: guess(columns, ["flow_lps", "flow", "flowrate"]),
      demand_lps: guess(columns, ["demand_lps", "demand"]),
      tank_level_m: guess(columns, ["tank_level_m", "tank_level"]),
    });
  }, [uploadResult]);
  return <>
    <SectionTitle eyebrow="DATA OPERATIONS" title="Dataset management" subtitle="Scenario datasets, CSV validation and export. Raw user uploads are preserved separately from generated scenarios." action={<Tag tone="cyan" dot>8 BUILT-IN SCENARIOS</Tag>} />
    <div className="dataset-summary"><div><span className="dataset-summary-icon"><HardDrive size={18} /></span><div><b>{datasets.length}</b><small>registered datasets</small></div></div><div><span className="dataset-summary-icon cyan-box"><CheckCircle2 size={18} /></span><div><b>{datasets.reduce((sum, item) => sum + item.record_count, 0).toLocaleString()}</b><small>records available</small></div></div><div className="dataset-active"><span className="pulse-dot" /><div><small>ACTIVE DATASET</small><b>{SCENARIO_LABELS[scenario] || scenario}</b></div></div></div>
    <Panel title="Import historical measurements" subtitle="Validate, map and activate uploaded CSV data" className="upload-panel"><form className="upload-form" onSubmit={uploadCsv}><div className="upload-copy"><div className="upload-icon"><Upload size={19} /></div><div><b>Upload a CSV file</b><span>Required: timestamp and at least one of pressure_m, flow_lps, sensor_value. ISO-8601 timestamps; up to 15 MB.</span></div></div><input type="file" name="csv" accept=".csv,text/csv" required /><button className="button button-primary" disabled={uploading}>{uploading ? <LoaderCircle className="spin" size={14} /> : <Upload size={14} />}{uploading ? "Validating…" : "Validate & import"}</button></form>{uploadResult && <div className="dataset-mapping"><div className="mapping-head"><div><b>Column mapping</b><span>{uploadResult.name} · {uploadResult.record_count} validated rows</span></div><Tag tone="cyan">REVIEW BEFORE ACTIVATION</Tag></div><div className="mapping-grid">{Object.entries(mapping).map(([field, source]) => <label key={field}>{field}<select value={source} onChange={(event) => setMapping((current) => ({ ...current, [field]: event.target.value }))}><option value="">Not mapped</option>{uploadResult.columns.map((column) => <option key={column} value={column}>{column}</option>)}</select></label>)}</div><button className="button button-primary" onClick={() => activateDataset(uploadResult.id, mapping)}><CheckCircle2 size={14} />Activate mapped dataset</button></div>}</Panel>
    <Panel title="Available datasets" subtitle="Select a built-in scenario to update all monitoring views" action={<label className="search-box"><Search size={14} /><input value={search} onChange={(event) => setSearch(event.target.value)} placeholder="Search datasets" /></label>}>
      <div className="table-wrap"><table><thead><tr><th>Dataset</th><th>Scenario</th><th>Data source</th><th>Records</th><th>Created</th><th>Status</th><th>Actions</th></tr></thead><tbody>{datasets.map((item) => <tr key={item.id} className={scenario === item.id ? "selected-row" : ""}><td><b>{item.name}</b>{scenario === item.id && <span className="active-indicator">ACTIVE</span>}</td><td>{SCENARIO_LABELS[item.scenario] || item.scenario}</td><td className="source-cell">{item.source}</td><td>{item.record_count.toLocaleString()}</td><td>{formatTime(item.created_at)}</td><td><Tag tone={item.status === "ready" || item.status === "active" ? "green" : "cyan"} dot>{item.status}</Tag></td><td><div className="table-actions"><button className="icon-button" title="Preview dataset" onClick={() => openPreview(item.id)}><FileText size={14} /></button><a className="icon-button" title="Export CSV" href={`${API_ROOT}/api/datasets/${encodeURIComponent(item.id)}/export`}><Download size={14} /></a>{item.scenario === "uploaded" ? <button className="button button-small button-secondary" onClick={() => activateDataset(item.id, item.mapping || mapping)} disabled={scenario === item.id || item.status !== "validated" && item.status !== "active"}>{scenario === item.id ? <Check size={13} /> : null}{scenario === item.id ? "Active" : item.status === "validated" ? "Activate" : "Mapped"}</button> : <button className="button button-small button-secondary" onClick={() => setScenario(item.id)} disabled={scenario === item.id}>{scenario === item.id ? <Check size={13} /> : null}{scenario === item.id ? "Active" : "Use"}</button>}</div></td></tr>)}</tbody></table>{!datasets.length && <EmptyState icon={HardDrive} title="No datasets found" text="Try another search or upload a CSV file." />}</div>
    </Panel>
    <div className="dataset-info-grid"><div className="dataset-info"><FileText size={16} /><div><b>Scenario labels & data quality</b><p>Scenario labels and missing values are preserved. Uploaded CSVs remain separate until their asset IDs and units are mapped to this network.</p></div></div><div className="dataset-info"><Network size={16} /><div><b>Hydraulic model</b><p>Illustrative 8-node EPANET network. Generated WNTR results power the selected scenarios; see data/README.md for topology, parameters and limitations.</p></div></div></div>
  </>;
}

function PreviewModal({ preview, onClose }) {
  return <div className="modal-backdrop" onClick={onClose}><div className="preview-modal" onClick={(event) => event.stopPropagation()}><div className="modal-heading"><div><div className="eyebrow">DATASET PREVIEW</div><h2>{preview.dataset.name}</h2><span>{preview.dataset.record_count.toLocaleString()} records · {preview.dataset.source}</span></div><button className="icon-button" onClick={onClose} aria-label="Close preview"><X size={17} /></button></div><div className="preview-table-wrap"><table><thead><tr>{preview.columns.map((column) => <th key={column}>{column}</th>)}</tr></thead><tbody>{preview.rows.map((row, index) => <tr key={index}>{preview.columns.map((column) => <td key={column}>{row[column] || "—"}</td>)}</tr>)}</tbody></table></div><div className="modal-footer"><span>Showing first {preview.rows.length} rows</span><a className="button button-secondary button-small" href={`${API_ROOT}/api/datasets/${encodeURIComponent(preview.dataset.id)}/export`}><Download size={13} />Download CSV</a></div></div></div>;
}

function TrendChart({ data, xKey, series, unit }) {
  if (!data?.length) return <div className="chart-empty">No readings available for this interval.</div>;
  return <div className="chart-wrap"><ResponsiveContainer width="100%" height={230}><LineChart data={data} margin={{ top: 8, right: 5, bottom: 0, left: -18 }}><CartesianGrid stroke="#213540" strokeDasharray="3 5" vertical={false} /><XAxis dataKey={xKey} tick={{ fill: "#718993", fontSize: 10 }} axisLine={false} tickLine={false} minTickGap={27} /><YAxis tick={{ fill: "#718993", fontSize: 10 }} axisLine={false} tickLine={false} unit={unit === "m" ? "" : ""} width={40} /><Tooltip content={<ChartTooltip />} /><Legend verticalAlign="top" align="right" height={30} iconType="circle" iconSize={7} wrapperStyle={{ color: "#9aadb1", fontSize: "11px" }} />{series.map((item) => <Line key={item.key} type="monotone" dataKey={item.key} name={item.name} unit={item.unit} stroke={item.color} strokeWidth={2} strokeDasharray={item.dashed ? "4 4" : undefined} dot={false} activeDot={{ r: 4, strokeWidth: 0 }} connectNulls={false} />)}</LineChart></ResponsiveContainer></div>;
}
