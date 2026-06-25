import type { ButtonHTMLAttributes, ReactNode } from "react";

type LoadingButtonProps = ButtonHTMLAttributes<HTMLButtonElement> & {
  loading?: boolean;
  children: ReactNode;
};

export function LoadingButton({ loading = false, children, disabled, ...props }: LoadingButtonProps) {
  return (
    <button type="button" disabled={disabled || loading} aria-busy={loading} {...props}>
      <span>{loading ? "Running..." : children}</span>
    </button>
  );
}
