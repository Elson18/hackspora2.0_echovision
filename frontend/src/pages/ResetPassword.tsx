import React, { useState, useEffect } from "react";
import { useSearchParams, useNavigate } from "react-router-dom";
import { Lock } from "lucide-react";
import Input from "../components/ui/Input";
import Button from "../components/ui/Button";
import Card from "../components/ui/Card";
import Toast from "../components/ui/Toast";
import * as authApi from "../api/auth";

const ResetPassword: React.FC = () => {
  const [searchParams] = useSearchParams();
  const token = searchParams.get('token') || '';
  const [newPassword, setNewPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [toastMsg, setToastMsg] = useState("");
  const [toastOpen, setToastOpen] = useState(false);
  const navigate = useNavigate();

  useEffect(() => {
    if (!token) {
      setToastMsg('Missing password reset token');
      setToastOpen(true);
    }
  }, [token]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newPassword || newPassword !== confirmPassword) {
      setToastMsg('Passwords do not match');
      setToastOpen(true);
      return;
    }
    setLoading(true);
    try {
      const res = await authApi.resetPassword({ token, new_password: newPassword });
      if (res.success) {
        setToastMsg(res.data?.message || 'Password reset successful');
        setToastOpen(true);
        setTimeout(() => navigate('/login'), 1500);
      }
    } catch (err: any) {
      setToastMsg(err.message || 'Unable to reset password');
      setToastOpen(true);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-brand-bg flex items-center justify-center p-6 font-sans">
      <div className="w-full max-w-md">
        <div className="text-center space-y-2 mb-4">
          <h2 className="text-xl font-bold text-brand-textPrimary">Reset your password</h2>
          <p className="text-sm text-brand-textSecondary">Enter a new secure password to regain access.</p>
        </div>

        <Card className="bg-white border border-brand-border shadow-xl">
          <form onSubmit={handleSubmit} className="space-y-4 p-6">
            <div className="relative">
              <Lock className="absolute left-3 top-[38px] text-brand-textMuted" size={18} />
              <Input
                label="New password"
                type="password"
                placeholder="••••••••"
                value={newPassword}
                onChange={(e) => setNewPassword(e.target.value)}
                className="pl-10"
                required
              />
            </div>

            <div className="relative">
              <Lock className="absolute left-3 top-[38px] text-brand-textMuted" size={18} />
              <Input
                label="Confirm password"
                type="password"
                placeholder="••••••••"
                value={confirmPassword}
                onChange={(e) => setConfirmPassword(e.target.value)}
                className="pl-10"
                required
              />
            </div>

            <div className="pt-2">
              <Button type="submit" className="w-full" loading={loading}>
                Reset Password
              </Button>
            </div>
          </form>

          <div className="border-t border-brand-border mt-2 pt-3 text-center p-4">
            <p className="text-sm text-brand-textSecondary">
              Remember your password? <a className="font-semibold text-brand-primary hover:underline" onClick={() => navigate('/login')}>Sign in</a>
            </p>
          </div>
        </Card>

        <Toast message={toastMsg} type="info" isOpen={toastOpen} onClose={() => setToastOpen(false)} />
      </div>
    </div>
  );
};

export default ResetPassword;
