import { useState } from "react";
import { AppShell, type PageKey } from "./components/AppShell";
import { BacktestPage } from "./pages/BacktestPage";
import { ConfigPage } from "./pages/ConfigPage";
import { DataQualityPage } from "./pages/DataQualityPage";
import { DashboardPage } from "./pages/DashboardPage";
import { FactorsPage } from "./pages/FactorsPage";
import { ReportsPage } from "./pages/ReportsPage";

function renderPage(page: PageKey) {
  if (page === "factors") return <FactorsPage />;
  if (page === "config") return <ConfigPage />;
  if (page === "reports") return <ReportsPage />;
  if (page === "backtest") return <BacktestPage />;
  if (page === "data-quality") return <DataQualityPage />;
  return <DashboardPage />;
}

export default function App() {
  const [activePage, setActivePage] = useState<PageKey>("dashboard");

  return (
    <AppShell activePage={activePage} onNavigate={setActivePage}>
      {renderPage(activePage)}
    </AppShell>
  );
}
