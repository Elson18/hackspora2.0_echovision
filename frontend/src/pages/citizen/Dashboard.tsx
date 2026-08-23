import React, { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { getMyComplaints } from "../../api/complaints";
import { FileText, Loader2, AlertCircle, CheckCircle, ArrowUpRight, MessageSquarePlus } from "lucide-react";
import StatCard from "../../components/ui/StatCard";
import StatusBadge from "../../components/ui/StatusBadge";
import PriorityBadge from "../../components/ui/PriorityBadge";
import Button from "../../components/ui/Button";

export const CitizenDashboard: React.FC = () => {
  const navigate = useNavigate();
  const [complaints, setComplaints] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const fetchComplaints = async () => {
    try {
      setLoading(true);
      const res = await getMyComplaints(20, 0);
      if (res.success) {
        setComplaints(res.data);
      }
    } catch (err: any) {
      setError(err.message || "Failed to load complaints.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchComplaints();
  }, []);

  // Compute stat metrics locally
  const totalCount = complaints.length;
  const activeCount = complaints.filter(c => 
    !["RESOLVED", "CLOSED", "REJECTED"].includes(c.status)
  ).length;
  const resolvedCount = complaints.filter(c => c.status === "RESOLVED" || c.status === "CLOSED").length;
  const pendingCount = complaints.filter(c => c.status === "SUBMITTED" || c.status === "UNDER_REVIEW").length;

  if (loading) {
    return (
      <div className="h-[60vh] flex flex-col items-center justify-center gap-2">
        <Loader2 className="animate-spin text-brand-primary" size={32} />
        <p className="text-sm text-brand-textSecondary font-medium">Syncing portal stats...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-red-50 border border-red-200 text-brand-danger rounded-xl p-6 flex items-start gap-3">
        <AlertCircle size={20} className="shrink-0 mt-0.5" />
        <div>
          <h3 className="font-bold text-sm">Dashboard Error</h3>
          <p className="text-xs mt-1">{error}</p>
          <Button size="sm" variant="danger" className="mt-3" onClick={fetchComplaints}>
            Retry Sync
          </Button>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-8 font-sans text-left">
      {/* Header section */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold tracking-tight text-brand-textPrimary">Good Morning, Citizen 👋</h1>
          <p className="text-brand-textSecondary mt-1 text-sm md:text-base">
            Track your complaints and stay updated on municipality resolutions.
          </p>
        </div>
        <Button size="md" onClick={() => navigate("/citizen/chat")}>
          <MessageSquarePlus className="mr-2" size={18} /> Report Civic Issue
        </Button>
      </div>

      {/* Metrics Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
        <StatCard
          title="Total Complaints"
          value={totalCount}
          icon={<FileText size={20} />}
          description="Complaints submitted"
        />
        <StatCard
          title="Active Complaints"
          value={activeCount}
          icon={<AlertCircle className="text-brand-warning" size={20} />}
          description="Awaiting action or work in progress"
        />
        <StatCard
          title="Resolved Cases"
          value={resolvedCount}
          icon={<CheckCircle className="text-brand-success" size={20} />}
          description="Successfully completed issues"
        />
        <StatCard
          title="Pending Review"
          value={pendingCount}
          icon={<Loader2 className="text-brand-info animate-spin" size={20} />}
          description="Freshly submitted reports"
        />
      </div>

      {/* Recent Activity Table */}
      <div className="bg-white rounded-xl border border-brand-border shadow-sm overflow-hidden">
        <div className="px-6 py-4 border-b border-brand-border flex items-center justify-between">
          <h2 className="text-base font-bold text-brand-textPrimary">Recent Activity Log</h2>
          {complaints.length > 0 && (
            <Link to="/citizen/complaints" className="text-xs font-semibold text-brand-primary hover:underline flex items-center gap-1">
              View All Complaints <ArrowUpRight size={14} />
            </Link>
          )}
        </div>

        {complaints.length === 0 ? (
          <div className="py-16 px-6 text-center space-y-4 max-w-md mx-auto">
            <div className="h-12 w-12 rounded-full bg-brand-primaryLight text-brand-primary flex items-center justify-center mx-auto">
              <FileText size={24} />
            </div>
            <h3 className="font-bold text-lg text-brand-textPrimary">No complaints yet</h3>
            <p className="text-sm text-brand-textSecondary leading-relaxed">
              Report your first civic issue like potholes, leaking pipes, or broken streetlights using the AI chatbot.
            </p>
            <Button onClick={() => navigate("/citizen/chat")} className="mx-auto">
              Open Chat Assistant
            </Button>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse">
              <thead>
                <tr className="bg-brand-bg text-brand-textSecondary text-[11px] font-bold uppercase tracking-wider border-b border-brand-border">
                  <th className="px-6 py-3.5">ID</th>
                  <th className="px-6 py-3.5">Issue Summary</th>
                  <th className="px-6 py-3.5">Category</th>
                  <th className="px-6 py-3.5">Location</th>
                  <th className="px-6 py-3.5">Priority</th>
                  <th className="px-6 py-3.5">Status</th>
                  <th className="px-6 py-3.5">Date</th>
                  <th className="px-6 py-3.5 text-right">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-brand-border text-sm text-brand-textPrimary">
                {complaints.slice(0, 5).map((comp) => (
                  <tr key={comp._id} className="hover:bg-brand-bg/50 transition-colors">
                    <td className="px-6 py-4 font-mono text-xs font-semibold text-brand-primary">
                      {comp.complaint_id}
                    </td>
                    <td className="px-6 py-4 max-w-[200px] truncate font-medium">
                      {comp.title}
                    </td>
                    <td className="px-6 py-4 text-xs font-medium">
                      {comp.category}
                    </td>
                    <td className="px-6 py-4 text-xs text-brand-textSecondary max-w-[150px] truncate">
                      {comp.location?.address || "Unknown Coordinate"}
                    </td>
                    <td className="px-6 py-4">
                      <PriorityBadge priority={comp.priority} />
                    </td>
                    <td className="px-6 py-4">
                      <StatusBadge status={comp.status} />
                    </td>
                    <td className="px-6 py-4 text-xs text-brand-textSecondary">
                      {new Date(comp.created_at).toLocaleDateString()}
                    </td>
                    <td className="px-6 py-4 text-right">
                      <Button
                        size="sm"
                        variant="secondary"
                        onClick={() => navigate(`/citizen/complaints/${comp.complaint_id}`)}
                      >
                        Track
                      </Button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
};
export default CitizenDashboard;
