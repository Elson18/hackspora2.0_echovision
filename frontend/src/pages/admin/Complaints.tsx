import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { getMyComplaints, updateComplaint, deleteComplaint } from "../../api/complaints";
import { getDepartments } from "../../api/departments";
import { Loader2, Search, Filter, Trash, ArrowUpRight, Eye } from "lucide-react";
import Card from "../../components/ui/Card";
import StatusBadge from "../../components/ui/StatusBadge";
import PriorityBadge from "../../components/ui/PriorityBadge";
import Button from "../../components/ui/Button";
import Toast from "../../components/ui/Toast";

export const AdminComplaints: React.FC = () => {
  const navigate = useNavigate();
  const [complaints, setComplaints] = useState<any[]>([]);
  const [departments, setDepartments] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  // Filters
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState("ALL");
  const [priorityFilter, setPriorityFilter] = useState("ALL");
  const [deptFilter, setDeptFilter] = useState("ALL");

  const [toastMsg, setToastMsg] = useState("");
  const [toastOpen, setToastOpen] = useState(false);

  const fetchLists = async () => {
    try {
      setLoading(true);
      // Admin getMyComplaints returns all complaints
      const compRes = await getMyComplaints(100, 0);
      if (compRes.success) {
        setComplaints(compRes.data);
      }
      
      const deptRes = await getDepartments();
      if (deptRes.success) {
        setDepartments(deptRes.data);
      }
    } catch (err: any) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchLists();
  }, []);

  const handleDelete = async (complaintId: string) => {
    if (!window.confirm(`Are you sure you want to delete complaint ${complaintId}?`)) return;

    try {
      const res = await deleteComplaint(complaintId);
      if (res.success) {
        setToastMsg(`Complaint ${complaintId} deleted successfully.`);
        setToastOpen(true);
        setComplaints(prev => prev.filter(c => c.complaint_id !== complaintId));
      }
    } catch (err: any) {
      setToastMsg(err.message || "Failed to delete complaint.");
      setToastOpen(true);
    }
  };

  // Perform search and filter locally
  const filtered = complaints.filter(comp => {
    const matchesSearch =
      comp.complaint_id.toLowerCase().includes(search.toLowerCase()) ||
      comp.title.toLowerCase().includes(search.toLowerCase()) ||
      comp.description.toLowerCase().includes(search.toLowerCase());

    const matchesStatus = statusFilter === "ALL" || comp.status === statusFilter;
    const matchesPriority = priorityFilter === "ALL" || comp.priority === priorityFilter;
    
    const matchesDept = 
      deptFilter === "ALL" || 
      (comp.department_id && comp.department_id === deptFilter);

    return matchesSearch && matchesStatus && matchesPriority && matchesDept;
  });

  if (loading) {
    return (
      <div className="h-[60vh] flex flex-col items-center justify-center gap-2">
        <Loader2 className="animate-spin text-brand-primary" size={32} />
        <p className="text-sm text-brand-textSecondary font-medium">Loading complaints ledger...</p>
      </div>
    );
  }

  return (
    <div className="space-y-6 font-sans text-left pb-12">
      <div>
        <h1 className="text-3xl font-bold tracking-tight text-brand-textPrimary">Operations Complaint Ledger</h1>
        <p className="text-brand-textSecondary mt-1 text-sm md:text-base">
          Verify submissions, review AI routing suggestions, assign officers, and update complaint status logs.
        </p>
      </div>

      {/* Advanced Filters Card */}
      <Card className="p-4 bg-white border border-brand-border">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {/* Search bar */}
          <div className="relative">
            <Search className="absolute left-3 top-3 text-brand-textMuted" size={18} />
            <input
              type="text"
              placeholder="Search ID, title, text..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="w-full pl-10 pr-4 py-2 rounded-lg border border-brand-border bg-brand-bg text-sm text-brand-textPrimary focus:outline-none focus:border-brand-primary"
            />
          </div>

          {/* Status select */}
          <div className="flex items-center gap-2">
            <Filter size={14} className="text-brand-textMuted shrink-0" />
            <select
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value)}
              className="w-full border border-brand-border rounded-lg px-3 py-2 bg-white text-sm focus:outline-none focus:ring-1 focus:ring-brand-primary"
            >
              <option value="ALL">All Statuses</option>
              <option value="SUBMITTED">Submitted</option>
              <option value="UNDER_REVIEW">Under Review</option>
              <option value="VERIFIED">Verified</option>
              <option value="ASSIGNED">Assigned</option>
              <option value="IN_PROGRESS">In Progress</option>
              <option value="RESOLVED">Resolved</option>
              <option value="CLOSED">Closed</option>
              <option value="REOPENED">Reopened</option>
              <option value="REJECTED">Rejected</option>
            </select>
          </div>

          {/* Priority select */}
          <select
            value={priorityFilter}
            onChange={(e) => setPriorityFilter(e.target.value)}
            className="w-full border border-brand-border rounded-lg px-3 py-2 bg-white text-sm focus:outline-none focus:ring-1 focus:ring-brand-primary"
          >
            <option value="ALL">All Priorities</option>
            <option value="CRITICAL">Critical</option>
            <option value="HIGH">High</option>
            <option value="MEDIUM">Medium</option>
            <option value="LOW">Low</option>
          </select>

          {/* Department select */}
          <select
            value={deptFilter}
            onChange={(e) => setDeptFilter(e.target.value)}
            className="w-full border border-brand-border rounded-lg px-3 py-2 bg-white text-sm focus:outline-none focus:ring-1 focus:ring-brand-primary"
          >
            <option value="ALL">All Departments</option>
            {departments.map((d) => (
              <option key={d._id} value={d._id}>
                {d.name}
              </option>
            ))}
          </select>
        </div>
      </Card>

      {/* Main complaints datatable */}
      <div className="bg-white rounded-xl border border-brand-border shadow-sm overflow-hidden">
        {filtered.length === 0 ? (
          <div className="p-12 text-center text-brand-textSecondary">
            No complaints found matching selected filter combination.
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse">
              <thead>
                <tr className="bg-brand-bg text-brand-textSecondary text-[11px] font-bold uppercase tracking-wider border-b border-brand-border">
                  <th className="px-6 py-3.5">ID</th>
                  <th className="px-6 py-3.5">Issue Summary</th>
                  <th className="px-6 py-3.5">Category</th>
                  <th className="px-6 py-3.5">Priority</th>
                  <th className="px-6 py-3.5">Department</th>
                  <th className="px-6 py-3.5">Status</th>
                  <th className="px-6 py-3.5">Date</th>
                  <th className="px-6 py-3.5 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-brand-border text-sm text-brand-textPrimary">
                {filtered.map((comp) => (
                  <tr key={comp._id} className="hover:bg-brand-bg/50 transition-colors">
                    <td className="px-6 py-4 font-mono text-xs font-semibold text-brand-primary">
                      {comp.complaint_id}
                    </td>
                    <td className="px-6 py-4 font-medium max-w-[200px] truncate">
                      {comp.title}
                    </td>
                    <td className="px-6 py-4 text-xs font-semibold">
                      {comp.category}
                    </td>
                    <td className="px-6 py-4">
                      <PriorityBadge priority={comp.priority} />
                    </td>
                    <td className="px-6 py-4 text-xs text-brand-textSecondary">
                      {comp.department_id ? "Road Maintenance" : "Unassigned"}
                    </td>
                    <td className="px-6 py-4">
                      <StatusBadge status={comp.status} />
                    </td>
                    <td className="px-6 py-4 text-xs text-brand-textSecondary">
                      {new Date(comp.created_at).toLocaleDateString()}
                    </td>
                    <td className="px-6 py-4 text-right flex items-center justify-end gap-1.5">
                      <Button
                        size="sm"
                        variant="secondary"
                        onClick={() => navigate(`/admin/complaints/${comp.complaint_id}`)}
                        title="View Details / Manage"
                      >
                        <Eye size={14} />
                      </Button>
                      <Button
                        size="sm"
                        variant="danger"
                        onClick={() => handleDelete(comp.complaint_id)}
                        title="Delete complaint"
                      >
                        <Trash size={14} />
                      </Button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      <Toast
        message={toastMsg}
        type="info"
        isOpen={toastOpen}
        onClose={() => setToastOpen(false)}
      />
    </div>
  );
};
export default AdminComplaints;
