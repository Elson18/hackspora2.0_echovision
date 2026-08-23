import React, { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import {
  getComplaintDetails,
  getComplaintHistory,
  assignComplaint,
  updateComplaint,
  getComments,
  addComment
} from "../../api/complaints";
import { getDepartments } from "../../api/departments";
import { getOfficers } from "../../api/officers";
import {
  Loader2,
  AlertCircle,
  Building,
  User,
  ShieldCheck,
  MapPin,
  Clock,
  Sparkles,
  UserCheck,
  CheckCircle,
  AlertTriangle,
  MessageSquare
} from "lucide-react";
import Card from "../../components/ui/Card";
import Button from "../../components/ui/Button";
import Select from "../../components/ui/Select";
import StatusBadge from "../../components/ui/StatusBadge";
import PriorityBadge from "../../components/ui/PriorityBadge";
import Toast from "../../components/ui/Toast";

export const AdminComplaintDetail: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();

  const [complaint, setComplaint] = useState<any | null>(null);
  const [history, setHistory] = useState<any[]>([]);
  const [comments, setComments] = useState<any[]>([]);
  
  // Handlers lists
  const [departments, setDepartments] = useState<any[]>([]);
  const [officers, setOfficers] = useState<any[]>([]);
  
  // Assignment forms
  const [selectedDept, setSelectedDept] = useState("");
  const [selectedOfficer, setSelectedOfficer] = useState("");
  const [assigning, setAssigning] = useState(false);

  // Status transitions
  const [statusVal, setStatusVal] = useState("");
  const [statusNote, setStatusNote] = useState("");
  const [statusUpdating, setStatusUpdating] = useState(false);

  // Comments form
  const [newComment, setNewComment] = useState("");
  const [commenting, setCommenting] = useState(false);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const [toastMsg, setToastMsg] = useState("");
  const [toastType, setToastType] = useState<"success" | "error">("success");
  const [toastOpen, setToastOpen] = useState(false);

  const loadData = async () => {
    if (!id) return;
    try {
      setLoading(true);
      const detailsRes = await getComplaintDetails(id);
      if (detailsRes.success) {
        setComplaint(detailsRes.data);
        setStatusVal(detailsRes.data.status);
        setSelectedDept(detailsRes.data.department_id || "");
        setSelectedOfficer(detailsRes.data.assigned_officer_id || "");
        
        // Fetch comments
        const commentsRes = await getComments(detailsRes.data._id);
        if (commentsRes.success) {
          setComments(commentsRes.data);
        }
      }
      
      const histRes = await getComplaintHistory(id);
      if (histRes.success) {
        setHistory(histRes.data);
      }

      const deptsRes = await getDepartments();
      if (deptsRes.success) {
        setDepartments(deptsRes.data);
      }
    } catch (err: any) {
      setError(err.message || "Failed to load admin detail logs.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, [id]);

  // Dynamic fetch officers when selectedDept changes
  useEffect(() => {
    const fetchOfficersList = async () => {
      if (!selectedDept) {
        setOfficers([]);
        return;
      }
      try {
        const res = await getOfficers(selectedDept);
        if (res.success) {
          setOfficers(res.data);
        }
      } catch (err) {
        console.error(err);
      }
    };
    fetchOfficersList();
  }, [selectedDept]);

  const handleAssign = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!complaint || !selectedDept || !selectedOfficer) return;

    setAssigning(true);
    try {
      const res = await assignComplaint(complaint.complaint_id, selectedDept, selectedOfficer);
      if (res.success) {
        setToastMsg("Officer assigned successfully. Status updated to ASSIGNED.");
        setToastType("success");
        setToastOpen(true);
        loadData();
      }
    } catch (err: any) {
      setToastMsg(err.message || "Assignment failed.");
      setToastType("error");
      setToastOpen(true);
    } finally {
      setAssigning(false);
    }
  };

  const handleStatusChange = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!complaint || !statusVal) return;

    if (!window.confirm(`Confirm status transition of complaint to ${statusVal}?`)) return;

    setStatusUpdating(true);
    try {
      const res = await updateComplaint(complaint.complaint_id, {
        status: statusVal,
        note: statusNote || undefined
      });
      if (res.success) {
        setToastMsg("Complaint status updated successfully.");
        setToastType("success");
        setToastOpen(true);
        setStatusNote("");
        loadData();
      }
    } catch (err: any) {
      setToastMsg(err.message || "Failed to update status.");
      setToastType("error");
      setToastOpen(true);
    } finally {
      setStatusUpdating(false);
    }
  };

  const handlePostComment = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!complaint || !newComment.trim()) return;

    setCommenting(true);
    try {
      const res = await addComment(complaint.complaint_id, newComment);
      if (res.success) {
        setNewComment("");
        const commentsRes = await getComments(complaint._id);
        if (commentsRes.success) {
          setComments(commentsRes.data);
        }
      }
    } catch (err: any) {
      setToastMsg("Failed to add comment.");
      setToastType("error");
      setToastOpen(true);
    } finally {
      setCommenting(false);
    }
  };

  if (loading) {
    return (
      <div className="h-[60vh] flex flex-col items-center justify-center gap-2">
        <Loader2 className="animate-spin text-brand-primary" size={32} />
        <p className="text-sm text-brand-textSecondary font-medium">Loading administrative details...</p>
      </div>
    );
  }

  if (error || !complaint) {
    return (
      <div className="bg-red-50 border border-red-200 text-brand-danger rounded-xl p-6 flex items-start gap-3 text-left">
        <AlertCircle size={20} className="shrink-0 mt-0.5" />
        <div>
          <h3 className="font-bold text-sm">Detail Loading Failed</h3>
          <p className="text-xs mt-1">{error || "Complaint ID not found."}</p>
          <Button size="sm" variant="danger" className="mt-3" onClick={() => navigate("/admin/complaints")}>
            Back to Ledger
          </Button>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-8 font-sans text-left pb-12">
      {/* Header details */}
      <div className="border-b border-brand-border pb-6 flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
        <div>
          <span className="font-mono text-xs font-semibold text-brand-primary uppercase tracking-wider">{complaint.complaint_id}</span>
          <h1 className="text-3xl font-bold text-brand-textPrimary mt-2 leading-none">{complaint.title}</h1>
        </div>
        <div className="flex items-center gap-2">
          <PriorityBadge priority={complaint.priority} />
          <StatusBadge status={complaint.status} />
        </div>
      </div>

      {/* Duplicate Alert Banner */}
      {complaint.duplicate_of && (
        <div className="bg-amber-50 border border-brand-warning text-amber-800 rounded-xl p-4 flex items-start gap-3">
          <AlertTriangle className="text-brand-warning shrink-0 mt-0.5" size={20} />
          <div>
            <h4 className="font-bold text-sm">Potential Duplicate Flagged</h4>
            <p className="text-xs mt-1 leading-relaxed">
              This report shares proximity/category features with existing complaint{" "}
              <strong className="font-mono text-brand-primary">{complaint.duplicate_of}</strong>. Review logs before assigning.
            </p>
          </div>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Left column: description & history timelines */}
        <div className="lg:col-span-2 space-y-8">
          {/* Detailed Info Card */}
          <Card className="bg-white border border-brand-border space-y-4">
            <h3 className="font-bold text-sm text-brand-textPrimary uppercase tracking-wider text-xs border-b border-brand-border pb-2.5">
              Complaint Description & Location
            </h3>
            <p className="text-sm text-brand-textSecondary leading-relaxed">{complaint.description}</p>
            <div className="bg-brand-bg p-3 rounded-lg text-xs space-y-1.5 text-brand-textSecondary">
              <p>📍 <strong>Address</strong>: {complaint.location?.address}</p>
              <p>🌐 <strong>Coordinates</strong>: {complaint.location?.latitude}, {complaint.location?.longitude}</p>
            </div>
          </Card>

          {/* AI suggestion panel */}
          <Card className="bg-blue-50/20 border border-blue-200 space-y-4">
            <div className="flex items-center gap-2 text-brand-primary border-b border-blue-200 pb-2.5">
              <Sparkles size={18} />
              <h4 className="font-bold text-sm">Operational Suggestions (AI assessment)</h4>
            </div>
            
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 text-xs text-brand-textSecondary">
              <div>
                <span className="text-brand-textMuted uppercase font-bold tracking-wider text-[9px] block">Category suggestion</span>
                <strong className="text-sm text-brand-textPrimary mt-0.5 block">{complaint.category}</strong>
              </div>
              <div>
                <span className="text-brand-textMuted uppercase font-bold tracking-wider text-[9px] block">Severity recommendation</span>
                <strong className="text-sm text-brand-textPrimary mt-0.5 block">{complaint.severity}</strong>
              </div>
              <div>
                <span className="text-brand-textMuted uppercase font-bold tracking-wider text-[9px] block">Target department</span>
                <strong className="text-sm text-brand-textPrimary mt-0.5 block">Road Maintenance</strong>
              </div>
            </div>
            <p className="text-[10px] text-brand-textMuted italic">
              *(Note: AI recommendations are advisory and can be manually overridden via forms below)*
            </p>
          </Card>

          {/* Timeline and History Logs */}
          <Card className="bg-white border border-brand-border">
            <h3 className="font-bold text-sm text-brand-textPrimary uppercase tracking-wider text-xs border-b border-brand-border pb-2.5 mb-4 flex items-center gap-1.5">
              <Clock size={16} className="text-brand-primary" /> Transition history log
            </h3>
            
            <div className="relative border-l border-brand-border ml-3.5 space-y-4 pb-2">
              {history.map((hist, i) => (
                <div key={i} className="relative pl-6">
                  <div className="absolute -left-[5px] top-1.5 h-2.5 w-2.5 rounded-full bg-brand-primary" />
                  <div className="text-xs">
                    <span className="font-semibold text-brand-textPrimary">{hist.status}</span>
                    <span className="text-[10px] text-brand-textMuted ml-2">{new Date(hist.timestamp).toLocaleString()}</span>
                    {hist.note && <p className="text-brand-textSecondary mt-0.5">{hist.note}</p>}
                  </div>
                </div>
              ))}
            </div>
          </Card>

          {/* Comments Feed */}
          <Card className="bg-white border border-brand-border space-y-4">
            <h3 className="font-bold text-sm text-brand-textPrimary uppercase tracking-wider text-xs border-b border-brand-border pb-2.5 flex items-center gap-1.5">
              <MessageSquare size={16} className="text-brand-primary" /> Operations Comments
            </h3>
            
            <div className="space-y-3">
              {comments.map((comm) => (
                <div key={comm._id} className="p-3 bg-brand-bg rounded-xl text-xs space-y-1">
                  <div className="flex justify-between font-medium">
                    <span className="text-brand-textPrimary">{comm.user_name} ({comm.user_role})</span>
                    <span className="text-[10px] text-brand-textMuted">{new Date(comm.created_at).toLocaleDateString()}</span>
                  </div>
                  <p className="text-brand-textSecondary">{comm.comment}</p>
                </div>
              ))}
            </div>

            <form onSubmit={handlePostComment} className="flex gap-2">
              <input
                type="text"
                placeholder="Add notes or message regarding resolution..."
                value={newComment}
                onChange={(e) => setNewComment(e.target.value)}
                disabled={commenting}
                className="flex-1 px-4 py-2 bg-brand-bg border border-brand-border rounded-lg text-sm text-brand-textPrimary focus:outline-none"
              />
              <Button type="submit" loading={commenting}>Comment</Button>
            </form>
          </Card>
        </div>

        {/* Right column: Action forms */}
        <div className="space-y-6">
          {/* Assignment form */}
          <Card className="bg-white border border-brand-border space-y-4">
            <h3 className="font-bold text-sm text-brand-textPrimary uppercase tracking-wider text-xs border-b border-brand-border pb-2.5 flex items-center gap-1.5">
              <UserCheck size={16} className="text-brand-primary" /> Assign Handler
            </h3>
            
            <form onSubmit={handleAssign} className="space-y-4">
              <Select
                label="Department Allocation"
                options={[
                  { value: "", label: "Select Department..." },
                  ...departments.map((d) => ({ value: d._id, label: d.name }))
                ]}
                value={selectedDept}
                onChange={(e) => {
                  setSelectedDept(e.target.value);
                  setSelectedOfficer("");
                }}
                required
              />

              <Select
                label="Assigned Officer"
                options={[
                  { value: "", label: "Select Officer..." },
                  ...officers.map((o) => ({ value: o._id, label: o.full_name }))
                ]}
                value={selectedOfficer}
                onChange={(e) => setSelectedOfficer(e.target.value)}
                disabled={!selectedDept}
                required
              />

              <Button type="submit" className="w-full" loading={assigning}>
                Assign Complaint
              </Button>
            </form>
          </Card>

          {/* Status update form */}
          <Card className="bg-white border border-brand-border space-y-4">
            <h3 className="font-bold text-sm text-brand-textPrimary uppercase tracking-wider text-xs border-b border-brand-border pb-2.5 flex items-center gap-1.5">
              <CheckCircle size={16} className="text-brand-primary" /> Operations Status Override
            </h3>
            
            <form onSubmit={handleStatusChange} className="space-y-4">
              <Select
                label="Status Step"
                options={[
                  { value: "UNDER_REVIEW", label: "Under Review" },
                  { value: "VERIFIED", label: "Verified" },
                  { value: "ASSIGNED", label: "Assigned" },
                  { value: "IN_PROGRESS", label: "In Progress" },
                  { value: "RESOLVED", label: "Resolved" },
                  { value: "REOPENED", label: "Reopened" },
                  { value: "REJECTED", label: "Rejected" },
                  { value: "CLOSED", label: "Closed" }
                ]}
                value={statusVal}
                onChange={(e) => setStatusVal(e.target.value)}
              />

              <div>
                <label className="block text-sm font-medium text-brand-textPrimary mb-1.5">Transition Note</label>
                <textarea
                  placeholder="Reason for change or resolution details..."
                  value={statusNote}
                  onChange={(e) => setStatusNote(e.target.value)}
                  className="w-full border border-brand-border rounded-lg p-2.5 text-xs text-brand-textPrimary focus:outline-none focus:border-brand-primary"
                  rows={3}
                />
              </div>

              <Button type="submit" className="w-full" variant="secondary" loading={statusUpdating}>
                Update Status
              </Button>
            </form>
          </Card>
        </div>
      </div>

      <Toast
        message={toastMsg}
        type={toastType}
        isOpen={toastOpen}
        onClose={() => setToastOpen(false)}
      />
    </div>
  );
};
export default AdminComplaintDetail;
