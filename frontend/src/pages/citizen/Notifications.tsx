import React, { useEffect, useState } from "react";
import { getNotifications, markNotificationAsRead } from "../../api/notifications";
import { Loader2, Bell, Check, Inbox } from "lucide-react";
import Card from "../../components/ui/Card";
import Button from "../../components/ui/Button";

export const CitizenNotifications: React.FC = () => {
  const [notifications, setNotifications] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  const fetchNotifs = async () => {
    try {
      const res = await getNotifications();
      if (res.success) {
        setNotifications(res.data);
      }
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchNotifs();
  }, []);

  const handleMarkRead = async (id: string) => {
    try {
      const res = await markNotificationAsRead(id);
      if (res.success) {
        // Update local state list
        setNotifications(prev =>
          prev.map(n => (n._id === id ? { ...n, is_read: true } : n))
        );
      }
    } catch (err) {
      console.error(err);
    }
  };

  if (loading) {
    return (
      <div className="h-[60vh] flex flex-col items-center justify-center gap-2">
        <Loader2 className="animate-spin text-brand-primary" size={32} />
        <p className="text-sm text-brand-textSecondary font-medium">Fetching notifications...</p>
      </div>
    );
  }

  return (
    <div className="max-w-3xl mx-auto space-y-6 font-sans text-left">
      <div>
        <h1 className="text-3xl font-bold tracking-tight text-brand-textPrimary">Notification Center</h1>
        <p className="text-brand-textSecondary mt-1 text-sm md:text-base">
          View updates on your complaints, department allocations, and resolution logs.
        </p>
      </div>

      <Card className="bg-white border border-brand-border p-4 divide-y divide-brand-border/60">
        {notifications.length === 0 ? (
          <div className="py-16 text-center text-brand-textSecondary space-y-3 max-w-sm mx-auto">
            <div className="h-10 w-10 rounded-full bg-brand-secSurface text-brand-textMuted flex items-center justify-center mx-auto">
              <Inbox size={20} />
            </div>
            <h3 className="font-bold text-sm">Your inbox is clear</h3>
            <p className="text-xs">You'll receive alert updates here when status changes occur.</p>
          </div>
        ) : (
          notifications.map((notif) => (
            <div
              key={notif._id}
              className={`py-4 flex gap-4 items-start transition-colors ${
                !notif.is_read ? "bg-blue-50/20 px-3 rounded-lg -mx-3" : ""
              }`}
            >
              <div className="h-9 w-9 rounded-xl bg-blue-50 text-brand-primary flex items-center justify-center border border-blue-100 shrink-0">
                <Bell size={18} />
              </div>
              
              <div className="flex-1 space-y-1">
                <div className="flex items-center gap-2">
                  <h4 className="font-bold text-sm text-brand-textPrimary">{notif.title}</h4>
                  {!notif.is_read && (
                    <span className="h-2 w-2 rounded-full bg-brand-primary" />
                  )}
                </div>
                <p className="text-xs text-brand-textSecondary leading-relaxed">{notif.message}</p>
                {notif.complaint_id && (
                  <p className="text-[10px] font-mono text-brand-primary font-semibold">Ref: {notif.complaint_id}</p>
                )}
                <p className="text-[10px] text-brand-textMuted">{new Date(notif.created_at).toLocaleString()}</p>
              </div>

              {!notif.is_read && (
                <button
                  onClick={() => handleMarkRead(notif._id)}
                  title="Mark as read"
                  className="p-1.5 rounded-lg border border-brand-border hover:bg-white text-brand-textSecondary hover:text-brand-success hover:border-brand-success transition-all shrink-0"
                >
                  <Check size={14} />
                </button>
              )}
            </div>
          ))
        )}
      </Card>
    </div>
  );
};
export default CitizenNotifications;
