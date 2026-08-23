import React, { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import {
  getComplaintDetails,
  getComplaintHistory,
  getComments,
  addComment,
  reopenComplaint
} from "../../api/complaints";
import {
  Loader2,
  AlertCircle,
  Clock,
  MapPin,
  Building2,
  User,
  Paperclip,
  CheckCircle2,
  MessageSquare,
  Star,
  ChevronRight
} from "lucide-react";
import Card from "../../components/ui/Card";
import Button from "../../components/ui/Button";
import StatusBadge from "../../components/ui/StatusBadge";
import PriorityBadge from "../../components/ui/PriorityBadge";
import Modal from "../../components/ui/Modal";
import Toast from "../../components/ui/Toast";

export const ComplaintDetail: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();

  const [complaint, setComplaint] = useState<any | null>(null);
  const [history, setHistory] = useState<any[]>([]);
  const [comments, setComments] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  // Feedback states
  const [feedbackRating, setFeedbackRating] = useState(5);
  const [feedbackComment, setFeedbackComment] = useState("");
  const [submittingFeedback, setSubmittingFeedback] = useState(false);

  // Reopen states
  const [reopenReason, setReopenReason] = useState("");
  const [reopenModalOpen, setReopenModalOpen] = useState(false);
  const [submittingReopen, setSubmittingReopen] = useState(false);

  // Comment states
  const [newComment, setNewComment] = useState("");
  const [submittingComment, setSubmittingComment] = useState(false);

  const [toastMsg, setToastMsg] = useState("");
  const [toastType, setToastType] = useState<"success" | "error">("success");
  const [toastOpen, setToastOpen] = useState(false);

  const fetchData = async () => {
    if (!id) return;
    try {
      setLoading(true);
      const detailsRes = await getComplaintDetails(id);
      if (detailsRes.success) {
        setComplaint(detailsRes.data);
      }
      
      const historyRes = await getComplaintHistory(id);
      if (historyRes.success) {
        setHistory(historyRes.data);
      }

      const commentsRes = await getComments(detailsRes.data._id);
      if (commentsRes.success) {
        setComments(commentsRes.data);
      }
    } catch (err: any) {
      setError(err.message || "Failed to load complaint details.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, [id]);

  const handleFeedbackSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!complaint) return;
    
    // Import API call locally to avoid dependency cycles or use axios wrapper
    const { submitFeedback } = await import("../../api/complaints");
    setSubmittingFeedback(true);
    try {
      const res = await submitFeedback(complaint.complaint_id, feedbackRating, feedbackComment);
      if (res.success) {
        setToastMsg("Thank you for your feedback! Complaint closed.");
        setToastType("success");
        setToastOpen(true);
        fetchData();
      }
    } catch (err: any) {
      setToastMsg(err.message || "Failed to submit feedback.");
      setToastType("error");
      setToastOpen(true);
    } finally {
      setSubmittingFeedback(false);
    }
  };

  const handleReopenSubmit = async () => {
    if (!complaint || !reopenReason.trim()) return;
    
    setSubmittingReopen(true);
    try {
      const res = await reopenComplaint(complaint.complaint_id, reopenReason);
      if (res.success) {
        setToastMsg("Complaint reopened successfully.");
        setToastType("success");
        setToastOpen(true);
        setReopenModalOpen(false);
        setReopenReason("");
        fetchData();
      }
    } catch (err: any) {
      setToastMsg(err.message || "Failed to reopen complaint.");
      setToastType("error");
      setToastOpen(true);
    } finally {
      setSubmittingReopen(false);
    }
  };

  const handleAddComment = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!complaint || !newComment.trim()) return;

    setSubmittingComment(true);
    try {
      const res = await addComment(complaint.complaint_id, newComment);
      if (res.success) {
        setNewComment("");
        // Reload comments
        const commentsRes = await getComments(complaint._id);
        if (commentsRes.success) {
          setComments(commentsRes.data);
        }
      }
    } catch (err: any) {
      setToastMsg(err.message || "Failed to add comment.");
      setToastType("error");
      setToastOpen(true);
    } finally {
      setSubmittingComment(false);
    }
  };

  if (loading) {
    return (
      <div className="h-[60vh] flex flex-col items-center justify-center gap-2">
        <Loader2 className="animate-spin text-brand-primary" size={32} />
        <p className="text-sm text-brand-textSecondary font-medium">Fetching complaint timelines...</p>
      </div>
    );
  }

  if (error || !complaint) {
    return (
      <div className="bg-red-50 border border-red-200 text-brand-danger rounded-xl p-6 flex items-start gap-3 text-left">
        <AlertCircle size={20} className="shrink-0 mt-0.5" />
        <div>
          <h3 className="font-bold text-sm">Error Loading Complaint</h3>
          <p className="text-xs mt-1">{error || "Complaint ID not found."}</p>
          <Button size="sm" variant="danger" className="mt-3" onClick={() => navigate("/citizen")}>
            Back to Dashboard
          </Button>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-8 font-sans text-left pb-12">
      {/* Top Header details */}
      <div className="border-b border-brand-border pb-6 flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
        <div>
          <div className="flex items-center gap-2 text-xs font-semibold text-brand-textMuted uppercase tracking-wider">
            <span>Complaints</span> <ChevronRight size={12} /> <span className="font-mono text-brand-primary">{complaint.complaint_id}</span>
          </div>
          <h1 className="text-3xl font-bold text-brand-textPrimary mt-2 leading-none">{complaint.title}</h1>
          <p className="text-xs text-brand-textSecondary mt-2">
            Submitted on {new Date(complaint.created_at).toLocaleDateString()}
          </p>
        </div>
        <div className="flex items-center gap-2">
          <PriorityBadge priority={complaint.priority} />
          <StatusBadge status={complaint.status} />
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Left column: timeline & comments */}
        <div className="lg:col-span-2 space-y-8">
          {/* Status Timeline Card */}
          <Card className="bg-white border border-brand-border">
            <h2 className="text-base font-bold text-brand-textPrimary mb-6 flex items-center gap-2">
              <Clock size={18} className="text-brand-primary" /> Resolution Timeline
            </h2>
            
            <div className="relative border-l border-brand-border ml-3.5 space-y-6 pb-2">
              {history.map((hist, i) => (
                <div key={i} className="relative pl-6">
                  {/* Dot */}
                  <div className="absolute -left-[7px] top-1.5 h-3.5 w-3.5 rounded-full bg-white border-2 border-brand-primary flex items-center justify-center">
                    <div className="h-1.5 w-1.5 rounded-full bg-brand-primary" />
                  </div>
                  
                  {/* Content */}
                  <div>
                    <div className="flex items-center gap-2">
                      <span className="font-semibold text-sm text-brand-textPrimary">
                        {hist.status.replace("_", " ")}
                      </span>
                      <span className="text-[10px] text-brand-textMuted">
                        {new Date(hist.timestamp).toLocaleString()}
                      </span>
                    </div>
                    {hist.note && (
                      <p className="text-xs text-brand-textSecondary mt-1 leading-relaxed">{hist.note}</p>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </Card>

          {/* User Comments Feed */}
          <Card className="bg-white border border-brand-border space-y-6">
            <h2 className="text-base font-bold text-brand-textPrimary flex items-center gap-2">
              <MessageSquare size={18} className="text-brand-primary" /> Comments & Progress Notes
            </h2>
            
            {comments.length > 0 && (
              <div className="space-y-4">
                {comments.map((comm) => {
                  const isOfficer = comm.user_role === "OFFICER";
                  const isAdmin = comm.user_role === "ADMIN" || comm.user_role === "SUPER_ADMIN";
                  return (
                    <div key={comm._id} className="p-3 bg-brand-bg rounded-xl space-y-1.5 border border-brand-border/60">
                      <div className="flex justify-between items-center text-xs">
                        <span className="font-semibold text-brand-textPrimary">
                          {comm.user_name}{" "}
                          {isOfficer && <span className="text-[10px] bg-green-100 text-green-800 px-1.5 py-0.5 rounded ml-1">Officer</span>}
                          {isAdmin && <span className="text-[10px] bg-blue-100 text-brand-primary px-1.5 py-0.5 rounded ml-1">Admin</span>}
                        </span>
                        <span className="text-[10px] text-brand-textMuted">
                          {new Date(comm.created_at).toLocaleString()}
                        </span>
                      </div>
                      <p className="text-xs text-brand-textSecondary leading-relaxed">{comm.comment}</p>
                    </div>
                  );
                })}
              </div>
            )}

            <form onSubmit={handleAddComment} className="flex gap-2">
              <input
                type="text"
                placeholder="Add a comment or work update..."
                value={newComment}
                onChange={(e) => setNewComment(e.target.value)}
                disabled={submittingComment}
                className="flex-1 px-4 py-2 rounded-lg border border-brand-border bg-brand-bg text-sm text-brand-textPrimary focus:outline-none focus:border-brand-primary"
              />
              <Button type="submit" loading={submittingComment}>Comment</Button>
            </form>
          </Card>
        </div>

        {/* Right column: detailed metadata cards */}
        <div className="space-y-6">
          {/* Issue Details Card */}
          <Card className="bg-white border border-brand-border space-y-4">
            <h3 className="font-bold text-sm text-brand-textPrimary uppercase tracking-wider text-xs border-b border-brand-border pb-2.5">
              Issue description
            </h3>
            <p className="text-sm text-brand-textSecondary leading-relaxed">{complaint.description}</p>
            {complaint.ai_summary && (
              <div className="bg-brand-primaryLight border border-blue-100 p-3 rounded-lg text-xs">
                <span className="font-bold text-brand-primary uppercase tracking-wider text-[9px] block mb-1">🤖 AI Summary Recommendation</span>
                <p className="text-brand-primary">{complaint.ai_summary}</p>
              </div>
            )}
          </Card>

          {/* Location details card */}
          <Card className="bg-white border border-brand-border space-y-3">
            <h3 className="font-bold text-sm text-brand-textPrimary uppercase tracking-wider text-xs border-b border-brand-border pb-2.5 flex items-center gap-1.5">
              <MapPin size={14} className="text-brand-primary" /> Location Tagging
            </h3>
            <div className="text-xs text-brand-textSecondary space-y-1.5">
              <p>📍 <strong>Address</strong>: {complaint.location?.address || "Unknown"}</p>
              {complaint.location?.landmark && <p>🏢 <strong>Landmark</strong>: {complaint.location.landmark}</p>}
              {complaint.location?.city && <p>🏙️ <strong>City</strong>: {complaint.location.city}</p>}
              <p>🌐 <strong>Coordinates</strong>: {complaint.location?.latitude}, {complaint.location?.longitude}</p>
            </div>
          </Card>

          {/* Assignments Card */}
          {complaint.department_id && (
            <Card className="bg-white border border-brand-border space-y-3">
              <h3 className="font-bold text-sm text-brand-textPrimary uppercase tracking-wider text-xs border-b border-brand-border pb-2.5 flex items-center gap-1.5">
                <Building2 size={14} className="text-brand-primary" /> Assigned Handler
              </h3>
              <div className="text-xs text-brand-textSecondary space-y-1.5">
                <p>🏢 <strong>Department</strong>: Road Maintenance</p>
                {complaint.assigned_officer_id && (
                  <p>👮 <strong>Officer Profile ID</strong>: {complaint.assigned_officer_id}</p>
                )}
              </div>
            </Card>
          )}

          {/* Evidence Attachments Card */}
          {complaint.attachments && complaint.attachments.length > 0 && (
            <Card className="bg-white border border-brand-border space-y-3">
              <h3 className="font-bold text-sm text-brand-textPrimary uppercase tracking-wider text-xs border-b border-brand-border pb-2.5 flex items-center gap-1.5">
                <Paperclip size={14} className="text-brand-primary" /> Evidence Attachments
              </h3>
              <div className="grid grid-cols-2 gap-2">
                {complaint.attachments.map((att: any, i: number) => (
                  <a
                    key={i}
                    href={att.file_url}
                    target="_blank"
                    rel="noreferrer"
                    className="block relative aspect-video rounded-lg border border-brand-border overflow-hidden bg-brand-bg hover:opacity-90 transition-opacity"
                  >
                    {att.file_type.startsWith("image/") ? (
                      <img src={att.file_url} alt={att.file_name} className="h-full w-full object-cover" />
                    ) : (
                      <div className="h-full w-full flex items-center justify-center text-brand-primary font-bold text-xs">
                        PDF FILE
                      </div>
                    )}
                  </a>
                ))}
              </div>
            </Card>
          )}

          {/* RESOLUTION FEEDBACK / REOPEN ACTION BLOCKS */}
          {complaint.status === "RESOLVED" && (
            <Card className="border border-brand-success bg-green-50/40 space-y-4">
              <div className="flex items-center gap-2 text-brand-success border-b border-green-200 pb-2.5">
                <CheckCircle2 size={18} />
                <h4 className="font-bold text-sm">Issue Marked Resolved</h4>
              </div>

              {complaint.resolution_notes && (
                <div className="text-xs text-brand-textSecondary bg-white border border-brand-border p-3 rounded-lg leading-relaxed">
                  <strong>Resolution Notes</strong>: {complaint.resolution_notes}
                </div>
              )}

              {/* Citizen Rating Feedback Form */}
              <form onSubmit={handleFeedbackSubmit} className="space-y-3 text-xs">
                <p className="font-semibold text-brand-textPrimary">Provide Citizen Feedback:</p>
                <div className="flex items-center gap-1.5 text-brand-warning">
                  {[1, 2, 3, 4, 5].map((star) => (
                    <button
                      key={star}
                      type="button"
                      onClick={() => setFeedbackRating(star)}
                      className="p-1 hover:scale-110 transition-transform"
                    >
                      <Star
                        size={20}
                        fill={star <= feedbackRating ? "#F59E0B" : "none"}
                        stroke={star <= feedbackRating ? "#F59E0B" : "#94A3B8"}
                      />
                    </button>
                  ))}
                </div>

                <textarea
                  placeholder="Share details about your resolution experience..."
                  value={feedbackComment}
                  onChange={(e) => setFeedbackComment(e.target.value)}
                  className="w-full border border-brand-border rounded-lg p-2 bg-white text-xs text-brand-textPrimary focus:outline-none focus:border-brand-primary"
                  rows={2}
                />

                <div className="flex flex-col sm:flex-row gap-2">
                  <Button type="submit" size="sm" className="flex-1" loading={submittingFeedback}>
                    Submit Feedback & Close
                  </Button>
                  <Button
                    type="button"
                    size="sm"
                    variant="danger"
                    className="flex-1"
                    onClick={() => setReopenModalOpen(true)}
                  >
                    Reopen Complaint
                  </Button>
                </div>
              </form>
            </Card>
          )}
        </div>
      </div>

      {/* Reopen Reason Modal */}
      <Modal isOpen={reopenModalOpen} onClose={() => setReopenModalOpen(false)} title="Reopen Complaint">
        <div className="space-y-4 text-left">
          <p className="text-sm text-brand-textSecondary leading-relaxed">
            If the issue is not actually fixed, provide a description of why the resolution is incomplete.
          </p>
          <textarea
            placeholder="Reason for reopening (e.g. pothole was only partially filled)..."
            value={reopenReason}
            onChange={(e) => setReopenReason(e.target.value)}
            className="w-full border border-brand-border rounded-lg p-3 text-sm text-brand-textPrimary focus:outline-none focus:border-brand-primary"
            rows={4}
            required
          />
          <div className="flex justify-end gap-2 pt-2">
            <Button variant="secondary" onClick={() => setReopenModalOpen(false)}>
              Cancel
            </Button>
            <Button
              variant="danger"
              onClick={handleReopenSubmit}
              loading={submittingReopen}
              disabled={!reopenReason.trim()}
            >
              Confirm Reopen
            </Button>
          </div>
        </div>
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
export default ComplaintDetail;
