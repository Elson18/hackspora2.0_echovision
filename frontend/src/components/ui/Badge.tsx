import React, { HTMLAttributes } from "react";

interface BadgeProps extends HTMLAttributes<HTMLSpanElement> {
  variant?: "neutral" | "primary" | "success" | "danger" | "warning" | "info";
}

export const Badge: React.FC<BadgeProps> = ({
  children,
  variant = "neutral",
  className = "",
  ...props
}) => {
  const baseStyle = "inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold uppercase tracking-wide";
  
  const variants = {
    neutral: "bg-brand-secSurface text-brand-textSecondary",
    primary: "bg-brand-primaryLight text-brand-primary",
    success: "bg-green-100 text-brand-success",
    danger: "bg-red-100 text-brand-danger",
    warning: "bg-amber-100 text-brand-warning",
    info: "bg-sky-100 text-brand-info",
  };

  return (
    <span
      className={`${baseStyle} ${variants[variant]} ${className}`}
      {...props}
    >
      {children}
    </span>
  );
};
export default Badge;
