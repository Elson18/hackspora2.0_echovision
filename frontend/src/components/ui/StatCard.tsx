import React, { ReactNode } from "react";
import Card from "./Card";

interface StatCardProps {
  title: string;
  value: string | number;
  icon?: ReactNode;
  description?: string;
  trend?: {
    value: string;
    type: "up" | "down" | "neutral";
  };
}

export const StatCard: React.FC<StatCardProps> = ({
  title,
  value,
  icon,
  description,
  trend,
}) => {
  return (
    <Card className="flex items-start justify-between relative overflow-hidden" hoverable>
      <div className="flex-1">
        <p className="text-sm font-medium text-brand-textSecondary">{title}</p>
        <h3 className="text-3xl font-bold mt-1 text-brand-textPrimary tracking-tight">{value}</h3>
        {description && (
          <p className="text-xs text-brand-textMuted mt-1">{description}</p>
        )}
        {trend && (
          <div className="flex items-center gap-1 mt-2 text-xs">
            <span
              className={
                trend.type === "up"
                  ? "text-brand-success font-medium"
                  : trend.type === "down"
                  ? "text-brand-danger font-medium"
                  : "text-brand-textMuted"
              }
            >
              {trend.value}
            </span>
            <span className="text-brand-textMuted">vs last month</span>
          </div>
        )}
      </div>
      {icon && (
        <div className="flex items-center justify-center p-3 rounded-xl bg-brand-bg text-brand-primary border border-brand-border">
          {icon}
        </div>
      )}
    </Card>
  );
};
export default StatCard;
