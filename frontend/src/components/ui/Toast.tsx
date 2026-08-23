import React, { useEffect } from "react";
import { AlertCircle, CheckCircle, X } from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";

interface ToastProps {
  message: string;
  type?: "success" | "error" | "info";
  isOpen: boolean;
  onClose: () => void;
  duration?: number;
}

export const Toast: React.FC<ToastProps> = ({
  message,
  type = "success",
  isOpen,
  onClose,
  duration = 4000,
}) => {
  useEffect(() => {
    if (isOpen) {
      const timer = setTimeout(() => {
        onClose();
      }, duration);
      return () => clearTimeout(timer);
    }
  }, [isOpen, duration, onClose]);

  return (
    <AnimatePresence>
      {isOpen && (
        <motion.div
          initial={{ opacity: 0, y: 50, scale: 0.95 }}
          animate={{ opacity: 1, y: 0, scale: 1 }}
          exit={{ opacity: 0, scale: 0.95 }}
          className="fixed bottom-6 right-6 z-50 flex items-center gap-3 px-4 py-3 rounded-xl border bg-white shadow-lg min-w-[280px]"
          style={{
            borderColor:
              type === "success"
                ? "#16A34A"
                : type === "error"
                ? "#DC2626"
                : "#E2E8F0",
          }}
        >
          {type === "success" && (
            <CheckCircle className="text-brand-success shrink-0" size={20} />
          )}
          {type === "error" && (
            <AlertCircle className="text-brand-danger shrink-0" size={20} />
          )}
          
          <div className="flex-1 text-sm font-medium text-brand-textPrimary">
            {message}
          </div>
          
          <button
            onClick={onClose}
            className="text-brand-textMuted hover:text-brand-textPrimary transition-colors shrink-0"
          >
            <X size={16} />
          </button>
        </motion.div>
      )}
    </AnimatePresence>
  );
};
export default Toast;
