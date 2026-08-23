import React, { useState, useEffect } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import { resetPassword } from "../api/auth";
import { ShieldCheck, Lock, CheckCircle, XCircle } from "lucide-react";
import Input from "../components/ui/Input";
import Button from "../components/ui/Button";
import Card from "../components/ui/Card";
import Toast from "../components/ui/Toast";

export const ResetPasswordPage: React.FC = () => {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const urlToken = searchParams.get("token") || "";

  const [token, setToken] = useState(urlToken);
  const [newPassword, setNewPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [loading, setLoading] = useState(false);

  const [toastMsg, setToastMsg] = useState("");
  const [toastType, setToastType] = useState<"success" | "error">("success");
  const [toastOpen, setToastOpen] = useState(false);

  // Sync token from URL if it changes
  useEffect(() => {
    if (urlToken) {
      setToken(urlToken);
    }
  }, [urlToken]);

  // Real-time password validation states
  const valLength = newPassword.length >= 8;
  const valUpper = /[A-Z]/.test(newPassword);
  const valLower = /[a-z]/.test(newPassword);
  const valNumber = /[0-9]/.test(newPassword);
  const valSpecial = /[^A-Za-z0-9]/.test(newPassword);
  const valMatch = newPassword && newPassword === confirmPassword;

  const isFormValid =
    token.trim().length > 0 &&
    valLength &&
    valUpper &&
    valLower &&
    valNumber &&
    valSpecial &&
    valMatch;

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!isFormValid) return;

    setLoading(true);
    try {
      const res = await resetPassword({
        token,
        new_password: newPassword,
        confirm_password: confirmPassword,
      } as any);

      if (res.success) {
        setToastMsg("Password reset successfully! Redirecting to login...");
        setToastType("success");
        setToastOpen(true);
        setTimeout(() => {
          navigate("/login");
        }, 2000);
      }
    } catch (err: any) {
      setToastMsg(err.message || "Failed to reset password. Token may be invalid or expired.");
      setToastType("error");
      setToastOpen(true);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-brand-bg flex items-center justify-center p-6 font-sans">
      <div className="w-full max-w-md space-y-6 text-left">
        <div className="text-center space-y-2">
          <div className="inline-flex items-center gap-2 justify-center">
            <ShieldCheck className="text-brand-primary" size={32} />
            <span className="font-bold text-2xl text-brand-textPrimary tracking-tight">CitizenPortal</span>
          </div>
          <h2 className="text-xl font-bold text-brand-textPrimary">Reset Account Password</h2>
          <p className="text-sm text-brand-textSecondary">
            Establish a secure new password for your citizen login.
          </p>
        </div>

        <Card className="bg-white border border-brand-border shadow-xl">
          <form onSubmit={handleSubmit} className="space-y-4">
            <Input
              label="Reset Verification Token"
              placeholder="Enter your email verification token..."
              value={token}
              onChange={(e) => setToken(e.target.value)}
              disabled={!!urlToken}
              required
            />

            <div className="relative">
              <Lock className="absolute left-3 top-[38px] text-brand-textMuted" size={18} />
              <Input
                label="New Password"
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
                label="Confirm Password"
                type="password"
                placeholder="••••••••"
                value={confirmPassword}
                onChange={(e) => setConfirmPassword(e.target.value)}
                className="pl-10"
                required
              />
            </div>

            {/* Visual Password Strength Checklist */}
            <div className="bg-brand-bg border border-brand-border p-4 rounded-xl space-y-2 text-xs text-brand-textSecondary">
              <p className="font-semibold text-brand-textPrimary mb-1">Password Strength Requirements:</p>
              
              <div className="flex items-center gap-1.5">
                {valLength ? (
                  <CheckCircle className="text-brand-success shrink-0" size={14} />
                ) : (
                  <XCircle className="text-brand-textMuted shrink-0" size={14} />
                )}
                <span className={valLength ? "text-brand-textPrimary" : ""}>Minimum 8 characters</span>
              </div>

              <div className="flex items-center gap-1.5">
                {valUpper ? (
                  <CheckCircle className="text-brand-success shrink-0" size={14} />
                ) : (
                  <XCircle className="text-brand-textMuted shrink-0" size={14} />
                )}
                <span className={valUpper ? "text-brand-textPrimary" : ""}>At least one uppercase letter (A-Z)</span>
              </div>

              <div className="flex items-center gap-1.5">
                {valLower ? (
                  <CheckCircle className="text-brand-success shrink-0" size={14} />
                ) : (
                  <XCircle className="text-brand-textMuted shrink-0" size={14} />
                )}
                <span className={valLower ? "text-brand-textPrimary" : ""}>At least one lowercase letter (a-z)</span>
              </div>

              <div className="flex items-center gap-1.5">
                {valNumber ? (
                  <CheckCircle className="text-brand-success shrink-0" size={14} />
                ) : (
                  <XCircle className="text-brand-textMuted shrink-0" size={14} />
                )}
                <span className={valNumber ? "text-brand-textPrimary" : ""}>At least one number (0-9)</span>
              </div>

              <div className="flex items-center gap-1.5">
                {valSpecial ? (
                  <CheckCircle className="text-brand-success shrink-0" size={14} />
                ) : (
                  <XCircle className="text-brand-textMuted shrink-0" size={14} />
                )}
                <span className={valSpecial ? "text-brand-textPrimary" : ""}>At least one special symbol</span>
              </div>

              <div className="flex items-center gap-1.5 border-t border-brand-border/60 pt-1.5 mt-1.5">
                {valMatch ? (
                  <CheckCircle className="text-brand-success shrink-0" size={14} />
                ) : (
                  <XCircle className="text-brand-textMuted shrink-0" size={14} />
                )}
                <span className={valMatch ? "text-brand-textPrimary" : ""}>New passwords match</span>
              </div>
            </div>

            <div className="pt-2">
              <Button type="submit" className="w-full" loading={loading} disabled={!isFormValid}>
                Reset Password
              </Button>
            </div>
          </form>
        </Card>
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
export default ResetPasswordPage;
