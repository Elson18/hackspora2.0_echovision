import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { getMyComplaints } from "../../api/complaints";
import { Loader2, Search, Filter, ArrowUpRight } from "lucide-react";
import Card from "../../components/ui/Card";
import StatusBadge from "../../components/ui/StatusBadge";
import PriorityBadge from "../../components/ui/PriorityBadge";
import Button from "../../components/ui/Button";

export const CitizenComplaints: React.FC = () => {
  const navigate = useNavigate();
  const [complaints, setComplaints] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  
  // Filtering states
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState("ALL");
  const [priorityFilter, setPriorityFilter] = useState("ALL");

  useEffect(() => {
    const fetchList = async () => {
      try {
        const res = await getMyComplaints(100, 0);
        if (res.success) {
          setComplaints(res.data);
        }
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    fetchList();
  }, []);

  const filteredComplaints = complaints.filter((comp) => {
    const matchesSearch =
      comp.complaint_id.toLowerCase().includes(search.toLowerCase()) ||
      comp.title.toLowerCase().includes(search.toLowerCase()) ||
      comp.description.toLowerCase().includes(search.toLowerCase());
      
    const matchesStatus =
      statusFilter === "ALL" || comp.status === statusFilter;
      
    const matchesPriority =
      priorityFilter === "ALL" || comp.priority === priorityFilter;

    return matchesSearch && matchesStatus && matchesPriority;
  });

  if (loading) {
    return (
      <div className="h-[60vh] flex flex-col items-center justify-center gap-2">
        <Loader2 className="animate-spin text-brand-primary" size={32} />
        <p className="text-sm text-brand-textSecondary font-medium">Loading complaints list...</p>
      </div>
    );
  }

  return (
    <div className="space-y-6 font-sans text-left">
      <div>
        <h1 className="text-3xl font-bold tracking-tight text-brand-textPrimary">My Complaints Log</h1>
        <p className="text-brand-textSecondary mt-1 text-sm md:text-base">
          Manage, search, and view all civic issues you have reported.
        </p>
      </div>

      {/* Filter and Search Panel */}
      <Card className="p-4 bg-white border border-brand-border">
        <div className="flex flex-col lg:flex-row gap-4 items-center justify-between">
          <div className="relative w-full lg:max-w-md">
            <Search className="absolute left-3 top-3 text-brand-textMuted" size={18} />
            <input
              type="text"
              placeholder="Search by ID, summary, or description..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="w-full pl-10 pr-4 py-2 rounded-lg border border-brand-border bg-brand-bg text-brand-textPrimary focus:outline-none focus:border-brand-primary"
            />
          </div>

          <div className="flex flex-wrap items-center gap-4 w-full lg:w-auto">
            <div className="flex items-center gap-2 w-full sm:w-auto">
              <Filter size={16} className="text-brand-textSecondary shrink-0" />
              <select
                value={statusFilter}
                onChange={(e) => setStatusFilter(e.target.value)}
                className="w-full sm:w-auto border border-brand-border rounded-lg px-3 py-2 bg-white text-sm focus:outline-none focus:ring-1 focus:ring-brand-primary"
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
              </select>
            </div>

            <div className="flex items-center gap-2 w-full sm:w-auto">
              <select
                value={priorityFilter}
                onChange={(e) => setPriorityFilter(e.target.value)}
                className="w-full sm:w-auto border border-brand-border rounded-lg px-3 py-2 bg-white text-sm focus:outline-none focus:ring-1 focus:ring-brand-primary"
              >
                <option value="ALL">All Priorities</option>
                <option value="CRITICAL">Critical</option>
                <option value="HIGH">High</option>
                <option value="MEDIUM">Medium</option>
                <option value="LOW">Low</option>
              </select>
            </div>
          </div>
        </div>
      </Card>

      {/* Desktop List Table View */}
      <div className="hidden md:block bg-white rounded-xl border border-brand-border shadow-sm overflow-hidden">
        {filteredComplaints.length === 0 ? (
          <div className="p-12 text-center text-brand-textSecondary">
            No complaints found matching your query filters.
          </div>
        ) : (
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="bg-brand-bg text-brand-textSecondary text-[11px] font-bold uppercase tracking-wider border-b border-brand-border">
                <th className="px-6 py-3.5">ID</th>
                <th className="px-6 py-3.5">Issue Summary</th>
                <th className="px-6 py-3.5">Category</th>
                <th className="px-6 py-3.5">Priority</th>
                <th className="px-6 py-3.5">Status</th>
                <th className="px-6 py-3.5">Date</th>
                <th className="px-6 py-3.5 text-right">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-brand-border text-sm text-brand-textPrimary">
              {filteredComplaints.map((comp) => (
                <tr key={comp._id} className="hover:bg-brand-bg/50 transition-colors">
                  <td className="px-6 py-4 font-mono text-xs font-semibold text-brand-primary">
                    {comp.complaint_id}
                  </td>
                  <td className="px-6 py-4 font-medium max-w-[200px] truncate">{comp.title}</td>
                  <td className="px-6 py-4 text-xs">{comp.category}</td>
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
                      Track <ArrowUpRight className="ml-1" size={14} />
                    </Button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

      {/* Mobile Responsive Cards View */}
      <div className="md:hidden space-y-4">
        {filteredComplaints.length === 0 ? (
          <div className="p-12 text-center text-brand-textSecondary bg-white rounded-xl border border-brand-border">
            No complaints found matching your query filters.
          </div>
        ) : (
          filteredComplaints.map((comp) => (
            <Card key={comp._id} className="p-4 flex flex-col gap-3 bg-white">
              <div className="flex items-center justify-between border-b border-brand-border pb-2.5">
                <span className="font-mono text-xs font-bold text-brand-primary">{comp.complaint_id}</span>
                <span className="text-[11px] text-brand-textSecondary">{new Date(comp.created_at).toLocaleDateString()}</span>
              </div>
              
              <div className="space-y-1">
                <h4 className="font-semibold text-base text-brand-textPrimary">{comp.title}</h4>
                <p className="text-xs text-brand-textSecondary">Category: {comp.category}</p>
              </div>

              <div className="flex items-center gap-2">
                <PriorityBadge priority={comp.priority} />
                <StatusBadge status={comp.status} />
              </div>

              <div className="pt-2">
                <Button
                  size="sm"
                  className="w-full"
                  onClick={() => navigate(`/citizen/complaints/${comp.complaint_id}`)}
                >
                  Track Progress
                </Button>
              </div>
            </Card>
          ))
        )}
      </div>
    </div>
  );
};
export default CitizenComplaints;
