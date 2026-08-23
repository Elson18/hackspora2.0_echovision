import React, { useEffect, useState } from "react";
import { getMyComplaints, updateComplaint, resolveComplaint } from "../../api/complaints";
import { Loader2, AlertCircle, Inbox, CheckCircle, Clock, Play, Check } from "lucide-react";
import StatCard from "../../components/ui/StatCard";
import Card from "../../components/ui/Card";
import Button from "../../components/ui/Button";
import StatusBadge from "../../components/ui/StatusBadge";
import PriorityBadge from "../../components/ui/PriorityBadge";
import Modal from "../../components/ui/Modal";
import Toast from "../../components/ui/Toast";

export const OfficerDashboard: React.FC = () => {
  const [complaints, setComplaints] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  // Resolution modal state
  const [selectedCompId, setSelectedCompId] = useState<string | null>(null);
  const [resolutionNotes, setResolutionNotes] = useState("");
  const [submittingResolution, setSubmittingResolution] = useState(false);

  const [toastMsg, setToastMsg] = useState("");
  const [toastType, setToastType] = useState<"success" | "error">("success");
  const [toastOpen, setToastOpen] = useState(false);

  const fetchQueue = async () => {
    try {
      setLoading(true);
      const res = await getMyComplaints();
      if (res.success) {
        setComplaints(res.data);
      }
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchQueue();
  }, []);

  const handleStartWork = async (complaintId: string) => {
    try {
      const res = await updateComplaint(complaintId, { status: "IN_PROGRESS" });
      if (res.success) {
        setToastMsg("Started work. Status updated to IN_PROGRESS.");
        setToastType("success");
        setToastOpen(true);
        fetchQueue();
      }
    } catch (err: any) {
      setToastMsg(err.message || "Failed to update status.");
      setToastType("error");
      setToastOpen(true);
    }
  };

  const handleResolveClick = (complaintId: string) => {
    setSelectedCompId(complaintId);
    setResolutionNotes("");
  };

  const handleResolveSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedCompId || !resolutionNotes.trim()) return;

    setSubmittingResolution(true);
    try {
      const res = await resolveComplaint(selectedCompId, resolutionNotes);
      if (res.success) {
        setToastMsg("Complaint marked as RESOLVED.");
        setToastType("success");
        setToastOpen(true);
        setSelectedCompId(null);
        fetchQueue();
      }
    } catch (err: any) {
      setToastMsg(err.message || "Failed to resolve complaint.");
      setToastType("error");
      setToastOpen(true);
    } finally {
      setSubmittingResolution(false);
    }
  };

  // Local stat computations
  const totalAssigned = complaints.length;
  const inProgressCount = complaints.filter(c => c.status === "IN_PROGRESS").length;
  const resolvedCount = complaints.filter(c => c.status === "RESOLVED" || c.status === "CLOSED").length;
  const pendingCount = complaints.filter(c => c.status === "ASSIGNED" || c.status === "SUBMITTED" || c.status === "UNDER_REVIEW").length;

  if (loading) {
    return (
      <div className="h-[60vh] flex flex-col items-center justify-center gap-2">
        <Loader2 className="animate-spin text-brand-primary" size={32} />
        <p className="text-sm text-brand-textSecondary font-medium">Syncing work queue...</p>
      </div>
    );
  }

  return (
    <div className="space-y-8 font-sans text-left pb-12">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold tracking-tight text-brand-textPrimary">My Work Queue</h1>
        <p className="text-brand-textSecondary mt-1 text-sm md:text-base">
          Accept new calls, track operations milestones, and submit resolved resolution records.
        </p>
      </div>

      {/* Stats row */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
        <StatCard
          title="Assigned Tickets"
          value={totalAssigned}
          icon={<Inbox size={20} />}
          description="Total workloads"
        />
        <StatCard
          title="Pending Allocation"
          value={pendingCount}
          icon={<Clock className="text-brand-warning animate-pulse" size={20} />}
          description="Fresh assignments"
        />
        <StatCard
          title="In Progress"
          value={inProgressCount}
          icon={<Play className="text-brand-info" size={20} />}
          description="Under active repair"
        />
        <StatCard
          title="Resolved Solutions"
          value={resolvedCount}
          icon={<CheckCircle className="text-brand-success" size={20} />}
          description="Cleared workloads"
        />
      </div>

      {/* Assigned Tasks lists */}
      <div className="space-y-4">
        <h2 className="text-lg font-bold text-brand-textPrimary">Assigned Tasks Queue</h2>

        {complaints.length === 0 ? (
          <Card className="p-12 text-center text-brand-textSecondary max-w-md mx-auto space-y-3">
            <Inbox size={32} className="mx-auto text-brand-textMuted" />
            <h3 className="font-bold text-sm">Clear Queue</h3>
            <p className="text-xs">No pending or active complaints assigned to your profile today.</p>
          </Card>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {complaints.map((comp) => {
              const isPendingWork = comp.status === "ASSIGNED" || comp.status === "VERIFIED";
              const isInWork = comp.status === "IN_PROGRESS" || comp.status === "REOPENED";
              const isResolved = comp.status === "RESOLVED" || comp.status === "CLOSED";

              return (
                <Card key={comp._id} className="bg-white border border-brand-border p-6 flex flex-col justify-between" hoverable>
                  <div className="space-y-4">
                    <div className="flex items-center justify-between border-b border-brand-border pb-3">
                      <span className="font-mono text-xs font-semibold text-brand-primary">{comp.complaint_id}</span>
                      <div className="flex gap-1.5">
                        <PriorityBadge priority={comp.priority} />
                        <StatusBadge status={comp.status} />
                      </div>
                    </div>

                    <div className="space-y-1.5">
                      <h4 className="font-bold text-base text-brand-textPrimary">{comp.title}</h4>
                      <p className="text-xs text-brand-textSecondary leading-relaxed line-clamp-3">{comp.description}</p>
                    </div>

                    <div className="bg-brand-bg p-3 rounded-lg text-xs space-y-1 text-brand-textSecondary">
                      <p>📍 <strong>Location</strong>: {comp.location?.address}</p>
                      {comp.location?.landmark && <p>🏢 <strong>Landmark</strong>: {comp.location.landmark}</p>}
                      <p>📅 <strong>Age</strong>: {new Date(comp.created_at).toLocaleDateString()}</p>
                    </div>
                  </div>

                  {/* Actions buttons */}
                  <div className="border-t border-brand-border mt-6 pt-4 flex gap-2">
                    {isPendingWork && (
                      <Button
                        size="sm"
                        className="w-full"
                        onClick={() => handleStartWork(comp.complaint_id)}
                      >
                        Accept & Start Work
                      </Button>
                    )}
                    
                    {isInWork && (
                      <Button
                        size="sm"
                        className="w-full"
                        variant="success"
                        onClick={() => handleResolveClick(comp.complaint_id)}
                      >
                        Mark Resolved
                      </Button>
                    )}

                    {isResolved && (
                      <div className="w-full text-center text-xs font-semibold text-brand-success py-2 flex items-center justify-center gap-1">
                        <Check size={14} /> Resolution Submitted
                      </div>
                    )}
                  </div>
                </Card>
              );
            })}
          </div>
        )}
      </div>

      {/* Resolution Notes Modal */}
      <Modal
        isOpen={selectedCompId !== null}
        onClose={() => setSelectedCompId(null)}
        title="Submit Resolution Record"
      >
        <form onSubmit={handleResolveSubmit} className="space-y-4 text-left">
          <p className="text-sm text-brand-textSecondary">
            Describe the actions completed to resolve this incident. Notes will be visible to citizens.
          </p>
          
          <div>
            <label className="block text-sm font-medium text-brand-textPrimary mb-1.5">Resolution Notes</label>
            <textarea
              placeholder="e.g. Cleared garbage piles and disinfected dump areas..."
              value={resolutionNotes}
              onChange={(e) => setResolutionNotes(e.target.value)}
              className="w-full border border-brand-border rounded-lg p-2.5 text-sm text-brand-textPrimary focus:outline-none focus:border-brand-primary"
              rows={4}
              required
              minLength={5}
            />
          </div>

          <div className="flex justify-end gap-2 pt-2">
            <Button variant="secondary" type="button" onClick={() => setSelectedCompId(null)}>
              Cancel
            </Button>
            <Button type="submit" loading={submittingResolution} disabled={!resolutionNotes.trim()}>
              Confirm Resolution
            </Button>
          </div>
        </form>
      </Modal>

      <Toast
        message={toastMsg}
        type={toastType}
        isOpen={toastOpen}
        onClose={() => setToastOpen(false)}
      />
    </div>
  );
};
export default OfficerDashboard;
