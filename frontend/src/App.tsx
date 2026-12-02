import { useEffect, useState } from 'react';
import axios from 'axios';
import { useAppStore } from './store/useAppStore';
import { DatabaseExplorer } from './components/DatabaseExplorer';
import { DataCompareView } from './components/DataCompareView';
import { SchemaCompareView } from './components/SchemaCompareView';
import { QueryWorkspace } from './components/QueryWorkspace';
import { TableDetailPanel } from './components/TableDetailPanel';
import { FileUploadView } from './components/FileUploadView';
import { ScheduleManagerView } from './components/ScheduleManagerView';
import { DataWarehouseView } from './components/DataWarehouseView';
import { ApiBuilderView } from './components/ApiBuilderView';
import { ApiSchedulerView } from './components/ApiSchedulerView';
import { ApiShareDocView } from './components/ApiShareDocView';
import { SystemMonitoringView } from './components/SystemMonitoringView';
import { WebhooksView } from './components/WebhooksView';
import { TelegramBotView } from './components/TelegramBotView';
import { DarkoConsolidationView } from './components/DarkoConsolidationView';
import { S3GalleryView } from './components/S3GalleryView';
import { Panel, Group, Separator } from 'react-resizable-panels';
import { DatabaseZap, GitCompareArrows, Table2, Settings, HelpCircle, Sun, Moon, FileSpreadsheet, CalendarClock, Code2, Database, Webhook, Globe, Activity, Code, Send, Layers, PanelLeftClose, PanelLeftOpen, Images } from 'lucide-react';
import { SettingsModal } from './components/SettingsModal';
import { HelpModal } from './components/HelpModal';
import { AlertModal } from './components/AlertModal';
import { ToastContainer } from './components/ToastContainer';
import { LoginScreen } from './components/LoginScreen';
import clsx from 'clsx';

function App() {
  const matchShareToken = () => {
    const path = window.location.pathname;
    const match = path.match(/^\/(?:api\/)?share\/([^/]+)/);
    return match ? match[1] : null;
  };

  const shareToken = matchShareToken();
  if (shareToken) {
    return <ApiShareDocView token={shareToken} />;
  }

  const { 
    appMode, setAppMode, 
    theme, setTheme, 
    fontSize, gridDensity,
    setConnections,
    connections 
  } = useAppStore();
  const [isSettingsOpen, setIsSettingsOpen] = useState(false);
  const [isHelpOpen, setIsHelpOpen] = useState(false);
  const [isExplorerOpen, setIsExplorerOpen] = useState<boolean>(() => localStorage.getItem('darkosync_explorer_open') !== 'false');
  const toggleExplorer = () => {
    setIsExplorerOpen(prev => {
      const next = !prev;
      localStorage.setItem('darkosync_explorer_open', String(next));
      return next;
    });
  };
  const [isAuthenticated, setIsAuthenticated] = useState(() => sessionStorage.getItem('darkosync_auth') === 'true');

  const [isMobile, setIsMobile] = useState(window.innerWidth < 768);
  const [isMobileSidebarOpen, setIsMobileSidebarOpen] = useState(false);

  useEffect(() => {
    const handleResize = () => setIsMobile(window.innerWidth < 768);
    window.addEventListener('resize', handleResize);
    return () => window.removeEventListener('resize', handleResize);
  }, []);

  useEffect(() => {
    // Load persisted connections
    axios.get('/api/connections')
      .then(res => {
        if (res.data && Array.isArray(res.data)) {
          setConnections(res.data);
          // Warm up connections in the background
          if (res.data.length > 0) {
            axios.post('/api/warmup', res.data)
              .catch(e => console.warn('Warmup failed:', e));
          }
        }
      })
      .catch(err => console.error('Failed to load connections:', err));

    // Load templates
    axios.get('/api/templates')
      .then(res => {
        if (res.data && Array.isArray(res.data)) {
          const parsed = res.data.map((t: any) => {
            let parsedMappings = undefined;
            const mappingsRaw = t.tableMappings || t.table_mappings;
            if (mappingsRaw) {
              try { parsedMappings = typeof mappingsRaw === 'string' ? JSON.parse(mappingsRaw) : mappingsRaw; } catch(e) {}
            }
            return { 
              ...t, 
              sourceConnectionId: t.sourceConnectionId ?? t.source_connection_id ?? null,
              targetConnectionId: t.targetConnectionId ?? t.target_connection_id ?? null,
              tableMappings: parsedMappings,
              customQuerySource: t.customQuerySource ?? t.custom_query_source ?? '',
              customQueryTarget: t.customQueryTarget ?? t.custom_query_target ?? '',
              queryPrimaryKeys: t.queryPrimaryKeys ?? t.query_primary_keys ?? '',
            };
          });
          useAppStore.getState().setTemplates(parsed);
        }
      })
      .catch(err => console.error('Failed to load templates:', err));
  }, [setConnections]);

  useEffect(() => {
    if (theme === 'dark') {
      document.documentElement.classList.add('dark');
    } else {
      document.documentElement.classList.remove('dark');
    }
  }, [theme]);

  const modes = [
    { id: 'data' as const, label: 'Data', icon: GitCompareArrows, desc: 'Data Compare: Compare row data between databases' },
    { id: 'schema' as const, label: 'Schema', icon: Table2, desc: 'Schema Compare: Compare table structures' },
    { id: 'query' as const, label: 'Query', icon: Code2, desc: 'Query Workspace: Run custom SQL queries and compare results' },
    { id: 'file_upload' as const, label: 'Upload', icon: FileSpreadsheet, desc: 'Upload File: Upload Excel & CSV files to database (sch_excel schema)' },
    { id: 'schedule' as const, label: 'Jobs', icon: CalendarClock, desc: 'Scheduled Jobs: Automated data comparison tasks' },
    { id: 'dwh' as const, label: 'Warehouse', icon: Database, desc: 'Data Warehouse: Configure ClickHouse replication via Debezium & Kafka' },
    { id: 'system_monitor' as const, label: 'Monitor', icon: Activity, desc: 'Sistem Monitoring: Monitor server CPU, RAM, disk usage & set critical alerts' },
    { id: 'api_builder' as const, label: 'API Builder', icon: Code, desc: 'Build and deploy dynamic APIs from SQL queries' },
    { id: 'api_scheduler' as const, label: 'Scheduler', icon: Globe, desc: 'API Scheduler: Automate HTTP API requests & ingest JSON into ClickHouse/PostgreSQL' },
    { id: 'webhooks' as const, label: 'Webhooks', icon: Webhook, desc: 'Inbound Webhook receiver & JSON ingestion for Ginee, e-commerce, and external events' },
    { id: 'telegram_bot' as const, label: 'Telegram', icon: Send, desc: 'Bot Telegram: Broadcast & jadwalkan pesan Telegram dinamis dari SQL' },
    { id: 'darko_consolidation' as const, label: 'Consolidation', icon: Layers, desc: 'Konsolidasi & monitoring master data pelanggan antar ERP' },
    { id: 's3_gallery' as const, label: 'S3 Gallery', icon: Images, desc: 'Galeri gambar Amazon S3: Browse bucket, folder, filter per bulan & hapus foto' },
  ];

  if (!isAuthenticated) {
    return <LoginScreen onLogin={() => {
      sessionStorage.setItem('darkosync_auth', 'true');
      setIsAuthenticated(true);
    }} />;
  }

  return (
    <div className={clsx(
      "h-screen flex flex-col bg-bg-main text-text-main font-sans overflow-hidden",
      `font-size-${fontSize}`,
      `grid-${gridDensity}`
    )}>
      {/* Top Header Bar */}
      <header className="bg-bg-panel border-b border-border-main flex items-center justify-between gap-2 px-2 md:px-3 h-13 shrink-0 relative z-10">
        <div className="flex items-center gap-1.5 md:gap-2 min-w-0 flex-1">
          <div className="flex items-center gap-1.5 md:gap-2 shrink-0">
            {/* Mobile Menu Button */}
            <button 
              className="md:hidden p-1.5 text-text-muted hover:text-text-main hover:bg-bg-hover rounded transition-colors"
              onClick={() => setIsMobileSidebarOpen(true)}
            >
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M4 12h16M4 18h16" />
              </svg>
            </button>
            <div className="w-7 h-7 rounded-lg bg-gradient-to-br from-blue-500 to-cyan-400 flex items-center justify-center shadow-lg shadow-blue-500/20 hidden md:flex">
              <DatabaseZap className="w-4 h-4 text-white" />
            </div>
            <h1 className="text-xs lg:text-sm xl:text-base font-bold tracking-wide bg-gradient-to-r from-blue-400 to-cyan-300 bg-clip-text text-transparent truncate hidden sm:block">
              Darkosync Studio
            </h1>
            <button
              type="button"
              onClick={toggleExplorer}
              title={isExplorerOpen ? 'Sembunyikan Explorer' : 'Tampilkan Explorer'}
              className="hidden md:flex items-center justify-center p-1.5 rounded-lg text-text-muted hover:text-text-main hover:bg-bg-editor border border-transparent hover:border-border-main transition-colors cursor-pointer"
            >
              {isExplorerOpen ? <PanelLeftClose className="w-4 h-4" /> : <PanelLeftOpen className="w-4 h-4 text-blue-500" />}
            </button>
          </div>
          
          <div className="h-5 w-px bg-border-main mx-0.5 shrink-0 hidden sm:block" />
          
          {/* Mode tabs: scrollable on mobile/tablet, evenly distributed on desktop */}
          <nav className="flex items-center gap-0.5 lg:gap-1 min-w-0 flex-1 overflow-x-auto lg:overflow-visible lg:justify-evenly no-scrollbar">
            {modes.map(m => (
              <button
                key={m.id}
                onClick={() => setAppMode(m.id)}
                title={m.desc}
                className={clsx(
                  "flex flex-col items-center justify-center px-2 lg:px-1.5 xl:px-2.5 py-1.5 transition-all shrink-0 whitespace-nowrap border-b-2 cursor-pointer rounded-t",
                  appMode === m.id
                    ? "border-blue-500 text-blue-500 dark:text-blue-400 bg-blue-500/5 font-semibold"
                    : "border-transparent text-text-muted hover:text-text-main hover:bg-bg-editor/50"
                )}
              >
                <m.icon className="w-3.5 h-3.5 xl:w-4 xl:h-4 shrink-0" />
                <span className="text-[9px] sm:text-[10px] xl:text-[11px] leading-none mt-1">{m.label}</span>
              </button>
            ))}
          </nav>
        </div>
        
        <div className="flex items-center gap-1 md:gap-1.5 shrink-0">
          <div className="h-5 w-px bg-border-main mx-1 hidden md:block" />
          {/* Theme Toggle */}
          <button 
            onClick={() => setTheme(theme === 'dark' ? 'light' : 'dark')}
            className="flex flex-col items-center px-1 md:px-2 py-1 text-text-muted hover:text-text-main rounded transition-colors"
            title={theme === 'dark' ? "Switch to Light Theme" : "Switch to Dark Theme"}
          >
            {theme === 'dark' ? <Sun className="w-4 h-4 text-amber-400" /> : <Moon className="w-4 h-4 text-slate-600" />}
            <span className="text-[10px] leading-none mt-0.5 hidden md:block">Theme</span>
          </button>

          <button 
            onClick={() => setIsSettingsOpen(true)}
            className="flex flex-col items-center px-1 md:px-2 py-1 text-text-muted hover:text-text-main rounded transition-colors" 
            title="Settings"
          >
            <Settings className="w-4 h-4" />
            <span className="text-[10px] leading-none mt-0.5 hidden md:block">Settings</span>
          </button>
          <button 
            onClick={() => setIsHelpOpen(true)}
            className="flex flex-col items-center px-1 md:px-2 py-1 text-text-muted hover:text-text-main rounded transition-colors" 
            title="Help"
          >
            <HelpCircle className="w-4 h-4" />
            <span className="text-[10px] leading-none mt-0.5 hidden md:block">Help</span>
          </button>
        </div>
      </header>

      {/* Main Content */}
      <main className="flex-1 overflow-hidden relative">
        {/* Mobile Sidebar Overlay */}
        {isMobile && isMobileSidebarOpen && (
          <div className="absolute inset-0 z-50 flex">
            <div 
              className="absolute inset-0 bg-black/50" 
              onClick={() => setIsMobileSidebarOpen(false)}
            />
            <div className="relative w-[85%] max-w-sm h-full bg-bg-panel flex flex-col border-r border-border-main animate-in slide-in-from-left duration-200 shadow-xl">
              <div className="flex items-center justify-between p-3 border-b border-border-main">
                <div className="flex items-center gap-2">
                  <DatabaseZap className="w-5 h-5 text-blue-500" />
                  <span className="font-semibold text-text-main">Database Explorer</span>
                </div>
                <button 
                  onClick={() => setIsMobileSidebarOpen(false)}
                  className="p-1 rounded hover:bg-bg-editor text-text-muted hover:text-text-main"
                >
                  <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                  </svg>
                </button>
              </div>
              <div className="flex-1 overflow-hidden">
                <DatabaseExplorer />
              </div>
            </div>
          </div>
        )}

        {isMobile ? (
          <div className="h-full flex flex-col overflow-hidden w-full">
            <div className={clsx("h-full flex flex-col overflow-hidden", appMode !== 'data' && "hidden")}>
              <DataCompareView />
            </div>
            <div className={clsx("h-full flex flex-col overflow-hidden", appMode !== 'schema' && "hidden")}>
              <SchemaCompareView />
            </div>
            <div className={clsx("h-full flex flex-col overflow-hidden", appMode !== 'query' && "hidden")}>
              <QueryWorkspace />
            </div>
            {appMode === 'file_upload' && (
              <div className="h-full flex flex-col overflow-hidden">
                <FileUploadView />
              </div>
            )}
            {appMode === 'schedule' && (
              <div className="h-full flex flex-col overflow-hidden">
                <ScheduleManagerView />
              </div>
            )}
            <div className={clsx("h-full flex flex-col overflow-hidden", appMode !== 'explorer' && "hidden")}>
              <TableDetailPanel />
            </div>
            {appMode === 'dwh' && (
              <div className="h-full flex flex-col overflow-hidden">
                <DataWarehouseView />
              </div>
            )}
            {appMode === 'api_builder' && (
              <div className="h-full flex flex-col overflow-hidden">
                <ApiBuilderView />
              </div>
            )}
            {appMode === 'api_scheduler' && (
              <div className="h-full flex flex-col overflow-hidden">
                <ApiSchedulerView />
              </div>
            )}
            {appMode === 'webhooks' && (
              <div className="h-full flex flex-col overflow-hidden">
                <WebhooksView />
              </div>
            )}
            {appMode === 'darko_consolidation' && (
              <div className="h-full flex flex-col overflow-hidden">
                <DarkoConsolidationView />
              </div>
            )}
            {appMode === 's3_gallery' && (
              <div className="h-full flex flex-col overflow-hidden">
                <S3GalleryView />
              </div>
            )}
          </div>
        ) : (
          <Group orientation="horizontal">
            {/* Left Sidebar - Explorer (Collapsible, hidden in S3 Gallery) */}
            {isExplorerOpen && appMode !== 's3_gallery' && (
              <>
                <Panel id="explorer-panel" defaultSize="18%" minSize="12%" maxSize="30%">
                  <div className="h-full bg-bg-panel border-r border-border-main flex flex-col">
                    <DatabaseExplorer />
                  </div>
                </Panel>
                <Separator className="w-1 transition-all hover:bg-blue-500/50" />
              </>
            )}
            
            {/* Central Workspace */}
            <Panel id="workspace-panel" defaultSize={isExplorerOpen && appMode !== 's3_gallery' ? "82%" : "100%"}>
              <div className="h-full flex flex-col overflow-hidden">
                <div className={clsx("h-full flex flex-col overflow-hidden", appMode !== 'data' && "hidden")}>
                  <DataCompareView />
                </div>
                <div className={clsx("h-full flex flex-col overflow-hidden", appMode !== 'schema' && "hidden")}>
                  <SchemaCompareView />
                </div>
                <div className={clsx("h-full flex flex-col overflow-hidden", appMode !== 'query' && "hidden")}>
                  <QueryWorkspace />
                </div>
                {appMode === 'file_upload' && (
                  <div className="h-full flex flex-col overflow-hidden">
                    <FileUploadView />
                  </div>
                )}
                {appMode === 'schedule' && (
                  <div className="h-full flex flex-col overflow-hidden">
                    <ScheduleManagerView />
                  </div>
                )}
                <div className={clsx("h-full flex flex-col overflow-hidden", appMode !== 'explorer' && "hidden")}>
                  <TableDetailPanel />
                </div>
                {appMode === 'dwh' && (
                  <div className="h-full flex flex-col overflow-hidden">
                    <DataWarehouseView />
                  </div>
                )}
                {appMode === 'system_monitor' && (
                  <div className="h-full flex flex-col overflow-hidden">
                    <SystemMonitoringView />
                  </div>
                )}
                {appMode === 'api_builder' && (
                  <div className="h-full flex flex-col overflow-hidden">
                    <ApiBuilderView />
                  </div>
                )}
                {appMode === 'api_scheduler' && (
                  <div className="h-full flex flex-col overflow-hidden">
                    <ApiSchedulerView />
                  </div>
                )}
                {appMode === 'webhooks' && (
                  <div className="h-full flex flex-col overflow-hidden">
                    <WebhooksView />
                  </div>
                )}
                {appMode === 'telegram_bot' && (
                  <div className="h-full flex flex-col overflow-hidden">
                    <TelegramBotView />
                  </div>
                )}
                {appMode === 'darko_consolidation' && (
                  <div className="h-full flex flex-col overflow-hidden">
                    <DarkoConsolidationView />
                  </div>
                )}
                {appMode === 's3_gallery' && (
                  <div className="h-full flex flex-col overflow-hidden">
                    <S3GalleryView />
                  </div>
                )}
              </div>
            </Panel>
          </Group>
        )}
      </main>

      {/* Status Bar */}
      <footer className="bg-bg-editor border-t border-border-main h-7 flex items-center px-3 text-[11px] text-text-muted shrink-0 z-10">
        <span className="font-semibold text-text-main/60 hidden sm:block">Darkosync Studio <span className="font-normal text-text-muted/60">v2.0</span></span>
        <div className="flex-1" />
        <span className="flex items-center gap-1.5 text-[11px]">
          <DatabaseZap className="w-3 h-3 text-blue-500/60" />
          <span className="text-text-muted">{connections.length} <span className="hidden sm:inline">connection{connections.length !== 1 ? 's' : ''}</span></span>
          <span className="mx-1.5 text-border-main">|</span>
          <span className="flex items-center gap-1">
            <span className="w-1.5 h-1.5 rounded-full bg-green-500 animate-pulse" />
            <span className="text-green-500/80 font-medium">Ready</span>
          </span>
        </span>
      </footer>

      {/* Modals */}
      {isSettingsOpen && <SettingsModal onClose={() => setIsSettingsOpen(false)} />}
      {isHelpOpen && <HelpModal onClose={() => setIsHelpOpen(false)} />}
      <AlertModal />
      <ToastContainer />
    </div>
  );
}

export default App;
