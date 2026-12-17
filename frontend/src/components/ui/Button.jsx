import React from "react";

const VARIANTS = {
  primary: "bg-civic-navy text-white hover:bg-civic-navy-dark focus:ring-civic-navy",
  secondary: "bg-civic-sage text-white hover:bg-emerald-800 focus:ring-civic-sage",
  outline: "border border-slate-300 bg-white text-slate-700 hover:bg-slate-50 focus:ring-slate-400",
  danger: "bg-civic-crimson text-white hover:bg-red-900 focus:ring-civic-crimson",
  warning: "bg-civic-amber text-white hover:bg-amber-800 focus:ring-civic-amber",
  ghost: "text-slate-600 hover:bg-slate-100 focus:ring-slate-300",
};

const SIZES = {
  sm: "px-3 py-1.5 text-xs",
  md: "px-4 py-2 text-sm",
  lg: "px-5 py-2.5 text-base",
};

export function Button({
  children,
  variant = "primary",
  size = "md",
  className = "",
  disabled = false,
  loading = false,
  type = "button",
  ...props
}) {
  return (
    <button
      type={type}
      disabled={disabled || loading}
      className={`inline-flex items-center justify-center gap-2 rounded-md font-medium transition-colors focus:outline-none focus:ring-2 focus:ring-offset-1 disabled:cursor-not-allowed disabled:opacity-50 ${VARIANTS[variant] || VARIANTS.primary} ${SIZES[size] || SIZES.md} ${className}`}
      {...props}
    >
      {loading && (
        <span className="h-4 w-4 animate-spin rounded-full border-2 border-current border-t-transparent" />
      )}
      {children}
    </button>
  );
}
