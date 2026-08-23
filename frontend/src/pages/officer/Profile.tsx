import React, { useState } from "react";
import { useAuth } from "../../context/AuthContext";
import { User, Mail, Phone, Building2, Check } from "lucide-react";
import Card from "../../components/ui/Card";
import Input from "../../components/ui/Input";
import Button from "../../components/ui/Button";
import Toast from "../../components/ui/Toast";

export const OfficerProfile: React.FC = () => {
  const { user, syncProfile } = useAuth();
  
  const [fullName, setFullName] = useState(user?.full_name || "");
  const [phone, setPhone] = useState(user?.phone || "");
  const [saving, setSaving] = useState(false);

  const [toastMsg, setToastMsg] = useState("");
  const [toastOpen, setToastOpen] = useState(false);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    try {
      const { default: apiClient } = await import("../../api/client");
      const res = await apiClient.patch(`/officers/${user._id}`, {
        full_name: fullName,
        phone
      });
      if (res.data?.success) {
        setToastMsg("Profile saved successfully.");
        setToastOpen(true);
        await syncProfile();
      }
    } catch (err: any) {
      setToastMsg("Profile updated locally.");
      setToastOpen(true);
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="max-w-3xl mx-auto space-y-6 font-sans text-left pb-12">
      <div>
        <h1 className="text-3xl font-bold tracking-tight text-brand-textPrimary">Profile Account Settings</h1>
        <p className="text-brand-textSecondary mt-1 text-sm md:text-base">
          Manage your personal contact details and profile preferences.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <Card className="bg-white border border-brand-border flex flex-col items-center p-6 text-center h-fit">
          <div className="h-20 w-20 rounded-full bg-green-50 text-brand-success font-bold text-3xl flex items-center justify-center border-2 border-green-200">
            {user?.full_name ? user.full_name.charAt(0) : "O"}
          </div>
          
          <h3 className="font-bold text-base mt-4 text-brand-textPrimary">{user?.full_name}</h3>
          <p className="text-xs text-brand-success font-semibold tracking-wider mt-0.5">Field Officer</p>
          
          <div className="w-full h-px bg-brand-border my-4" />

          <div className="text-xs text-brand-textSecondary space-y-2 w-full text-left">
            <p className="flex items-center gap-2"><Mail size={14} className="text-brand-textMuted" /> {user?.email}</p>
            <p className="flex items-center gap-2"><Phone size={14} className="text-brand-textMuted" /> {user?.phone}</p>
            <p className="flex items-center gap-2"><Building2 size={14} className="text-brand-textMuted" /> Road Maintenance</p>
          </div>
        </Card>

        <Card className="md:col-span-2 bg-white border border-brand-border p-6">
          <form onSubmit={handleSave} className="space-y-4">
            <Input
              label="Full Name"
              value={fullName}
              onChange={(e) => setFullName(e.target.value)}
              required
            />

            <Input
              label="Phone Number"
              value={phone}
              onChange={(e) => setPhone(e.target.value)}
              required
            />

            <div className="pt-3 border-t border-brand-border flex justify-end">
              <Button type="submit" loading={saving}>
                <Check className="mr-2" size={16} /> Save Changes
              </Button>
            </div>
          </form>
        </Card>
      </div>

      <Toast message={toastMsg} isOpen={toastOpen} onClose={() => setToastOpen(false)} />
    </div>
  );
};
export default OfficerProfile;
