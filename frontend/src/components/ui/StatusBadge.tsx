import React from "react";
import Badge from "./Badge";

interface StatusBadgeProps {
  status: string;
}

export const StatusBadge: React.FC<StatusBadgeProps> = ({ status }) => {
  const normalized = status.toUpperCase().replace(/\s+/g, "_");

  switch (normalized) {
    case "SUBMITTED":
      return <Badge variant="neutral">Submitted</Badge>;
    case "UNDER_REVIEW":
      return <Badge variant="info">Under Review</Badge>;
    case "VERIFIED":
      return <Badge variant="primary">Verified</Badge>;
    case "ASSIGNED":
      return <Badge variant="warning">Assigned</Badge>;
    case "IN_PROGRESS":
      return <Badge variant="warning">In Progress</Badge>;
    case "RESOLVED":
      return <Badge variant="success">Resolved</Badge>;
    case "REOPENED":
      return <Badge variant="danger">Reopened</Badge>;
    case "REJECTED":
      return <Badge variant="danger">Rejected</Badge>;
    case "CLOSED":
      return <Badge variant="neutral">Closed</Badge>;
    default:
      return <Badge variant="neutral">{status}</Badge>;
  }
};
export default StatusBadge;
