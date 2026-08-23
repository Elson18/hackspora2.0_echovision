import React from "react";
import Badge from "./Badge";

interface PriorityBadgeProps {
  priority: string;
}

export const PriorityBadge: React.FC<PriorityBadgeProps> = ({ priority }) => {
  const normalized = priority.toUpperCase();

  switch (normalized) {
    case "CRITICAL":
      return <Badge variant="danger" className="border border-red-200">Critical</Badge>;
    case "HIGH":
      return <Badge variant="danger">High</Badge>;
    case "MEDIUM":
      return <Badge variant="warning">Medium</Badge>;
    case "LOW":
      return <Badge variant="success">Low</Badge>;
    default:
      return <Badge variant="neutral">{priority}</Badge>;
  }
};
export default PriorityBadge;
