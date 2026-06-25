import type { ReactNode } from "react";

export type PageKey = "dashboard" | "backtest" | "reports" | "data-quality" | "factors" | "config";

type NavItem = {
  key: PageKey;
  label: string;
  icon: string;
};

const navItems: NavItem[] = [
  { key: "dashboard", label: "Dashboard", icon: "D" },
  { key: "backtest", label: "Backtest", icon: "B" },
  { key: "reports", label: "Reports", icon: "R" },
  { key: "data-quality", label: "Data Quality", icon: "Q" },
  { key: "factors", label: "Factors", icon: "F" },
  { key: "config", label: "Config", icon: "C" }
];

type AppShellProps = {
  activePage: PageKey;
  onNavigate: (page: PageKey) => void;
  children: ReactNode;
};

export function AppShell({ activePage, onNavigate, children }: AppShellProps) {
  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-mark">Q</div>
          <div>
            <div className="brand-title">Quant System</div>
            <div className="brand-subtitle">Research Console</div>
          </div>
        </div>
        <nav className="nav-list" aria-label="Main navigation">
          {navItems.map((item) => (
            <button
              key={item.key}
              type="button"
              aria-current={activePage === item.key ? "page" : undefined}
              className={`nav-item ${activePage === item.key ? "active" : ""}`}
              onClick={() => onNavigate(item.key)}
            >
              <span className="nav-icon" aria-hidden="true">
                {item.icon}
              </span>
              <span className="nav-label">{item.label}</span>
            </button>
          ))}
        </nav>
      </aside>
      <main className="main-content">{children}</main>
    </div>
  );
}
