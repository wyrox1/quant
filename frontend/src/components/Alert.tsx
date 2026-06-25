import type { ReactNode } from "react";

type AlertProps = {
  tone: "success" | "warning" | "error" | "info";
  children: ReactNode;
};

export function Alert({ tone, children }: AlertProps) {
  return (
    <div className={`alert-box ${tone}`} role={tone === "error" ? "alert" : "status"}>
      {children}
    </div>
  );
}
